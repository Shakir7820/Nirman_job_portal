from flask import Flask, render_template, request, session, redirect, flash
from flask_mail import Mail, Message
import random
from werkzeug.utils import secure_filename
import os
from flask import redirect, url_for
import pymysql
from database import mysql
from dotenv import load_dotenv
load_dotenv()

from supabase import create_client, Client
import uuid


app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Supabase Configuration
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_PUBLISHABLE_KEY")

supabase: Client = None

if SUPABASE_URL and SUPABASE_KEY:
    supabase = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("Supabase Connected Successfully")
else:
    print("Supabase Configuration Missing")
    

def upload_to_supabase(file, bucket_name, folder_name, is_public=False):
    if supabase is None:
        raise Exception("Supabase configuration missing")

    if not file or not file.filename:
        raise ValueError("Please select a file")

    filename = secure_filename(file.filename)
    extension = os.path.splitext(filename)[1].lower()

    # Unique filename
    unique_filename = f"{uuid.uuid4().hex}{extension}"
    file_path = f"{folder_name}/{unique_filename}"

    # Read file
    file_data = file.read()

    # Upload to Supabase Storage
    supabase.storage.from_(bucket_name).upload(
        path=file_path,
        file=file_data,
        file_options={
            "content-type": file.mimetype or "application/octet-stream",
            "upsert": "false"
        }
    )

    # Public bucket: return public URL
    if is_public:
        return supabase.storage.from_(bucket_name).get_public_url(file_path)

    # Private bucket: return only storage path
    return file_path

#==========================================blueprints====================================================

from blueprints.AdminCRM_main import AdminCRM

from blueprints.Admin_ownerlist import Admin_ownerlist
from blueprints.Admin_workerlist import Admin_workerlist
from blueprints.Admin_jobcountlist import Admin_jobcountlist
from blueprints.Admin_jobdeletelist import Admin_jobdeletelist
from blueprints.Admin_countExternalwork import Admin_countExternalwork
from blueprints.Admin_Extcount_Delete import Admin_Extcount_Delete
from blueprints.Admin_appliedjoblist import Admin_appliedjoblist
from blueprints.Admin_hiredelete import Admin_hiredelete
from blueprints.Admin_hiredworkerlist import Admin_hiredworkerlist
from blueprints.Admin_hiredelete12 import Admin_hiredelete12

#================================================== import Veriable use ======================================================

app.register_blueprint(AdminCRM)
app.register_blueprint(Admin_ownerlist)
app.register_blueprint(Admin_workerlist)
app.register_blueprint(Admin_jobcountlist)
app.register_blueprint(Admin_jobdeletelist)
app.register_blueprint(Admin_countExternalwork)
app.register_blueprint(Admin_Extcount_Delete)
app.register_blueprint(Admin_appliedjoblist)
app.register_blueprint(Admin_hiredelete)
app.register_blueprint(Admin_hiredworkerlist)
app.register_blueprint(Admin_hiredelete12)



# ===================================== MySQL Configuration =====================================

app.config['MYSQL_HOST'] = os.getenv('MYSQL_HOST')
app.config['MYSQL_PORT'] = int(os.getenv('MYSQL_PORT', 3306))
app.config['MYSQL_USER'] = os.getenv('MYSQL_USER')
app.config['MYSQL_PASSWORD'] = os.getenv('MYSQL_PASSWORD')
app.config['MYSQL_DB'] = os.getenv('MYSQL_DB')

mysql.init_app(app)



# =================================== Email configration ============================================================

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False

app.config['MAIL_USERNAME'] = 'ccoshakir@gmail.com'
app.config['MAIL_PASSWORD'] = 'vcwxbmjhpctnyhsa'

mail = Mail(app)



#================================= Home page =========================================================================

@app.route('/')
def home():
    return render_template('index.html')



#========================================= owner Infromation work ===========================================================



#======================================== contact us ============================================================

@app.route('/contactpage', methods=['POST'])
def contactpage():

    name = request.form.get('name')
    number = request.form.get('number')
    service = request.form.get('service')
    message = request.form.get('message')

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO contact_us
        (contact_name, contact_number, contact_service, contact_message)
        VALUES (%s, %s, %s, %s)
    """, (name, number, service, message))

    mysql.connection.commit()
    cur.close()

    return redirect(url_for('contact_success'))



#--------------------------------------------------------------------------------------------------------------
@app.route('/contact-success')
def contact_success():
    return render_template('contact_us_message_successful.html')



#========================================= owner Infromation work ===========================================================


# ======================================= Woner Registratration form ============================================================

@app.route('/owner_Register', methods=['GET', 'POST'])
def owner_Register():

    if request.method == 'POST':

        try:
            # Owner photo Supabase Storage mein upload
            owner_photo1 = request.files.get('owner_photo')

            photos_path = upload_to_supabase(
                file=owner_photo1,
                bucket_name="owner-photos",
                folder_name="owners",
                is_public=True
            )

            # Owner details
            fullname = str(request.form['fullname'])
            mobile = str(request.form['mobile'])
            email = str(request.form['email'])
            state = str(request.form['state'])
            district = str(request.form['district'])
            city = str(request.form['city'])

            # Save details in Aiven MySQL
            cur = mysql.connection.cursor()

            cur.execute("""
                INSERT INTO owner_registration
                (owner_photo, fullname, mobile, email, state, district, city)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                photos_path,
                fullname,
                mobile,
                email,
                state,
                district,
                city
            ))

            mysql.connection.commit()
            cur.close()

            return render_template('owner_Registration_Successful.html')

        except Exception as e:
            mysql.connection.rollback()
            print("OWNER REGISTRATION ERROR:", e)
            return f"Registration failed: {str(e)}", 500

    return render_template("owner_Register.html")



#=================================== owner Registration successfull page ====================================================

@app.route('/owner_Registration_Successful')
def owner_Registration_Successful():
    return render_template('owner_Registration_Successful.html')



# ====================================== owner login page  ============================================================

@app.route('/owner_login')
def owner_login():
    return render_template('owner_login.html')



#======================================== owner password send on Email successfull ====================================

import secrets

@app.route('/owner_email_send_successfully', methods=['POST'])
def send_email():

    owner_email = request.form.get('owner_email')

    if not owner_email:
        return "Email is required", 400

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT email FROM owner_registration WHERE email=%s",
        (owner_email,)
    )
    receive_email_from_database = cur.fetchone()
    cur.close()

    if receive_email_from_database:

        # Generate a new 6-digit OTP for every request
        otp = str(secrets.randbelow(900000) + 100000)

        # Store OTP and email in session
        session['otp'] = otp
        session['owner_email'] = owner_email

        msg = Message(
            "Password Verification",
            sender=app.config['MAIL_USERNAME'],
            recipients=[owner_email]
        )

        msg.body = f"Your Nirman Portal OTP is: {otp}"

        mail.send(msg)

        return render_template('owner_otp.html')

    else:
        return render_template(
            "owner_emailNotregister.html",
            owner_email1=owner_email
        )

#======================================= woner Enter Password receied from Email ======================================
otp = random.randint(100000, 999999)
@app.route('/owner_login', methods=['POST'])
def owner_otpR():

    Enter_otp = request.form.get("Enter_otp")

    if Enter_otp == session.get("otp"):  # Password check (agar karna ho)
        return redirect(url_for("owner_loginNow"))
    else:
        return render_template("owner_invalid_pass.html", Enter_otp=Enter_otp) 

@app.route("/owner_email_send_successfully")
def owner_email_send_successfully():
    return render_template("owner_otp.html")


# ============================================== owner worker_profile see ===================================================

@app.route('/owner_loginNow')
def owner_loginNow():
    cur = mysql.connection.cursor()

    cur.execute("""
    UPDATE worker_registration
    SET is_hired = 0,
        hire_time = NULL
    WHERE is_hired = 1
    AND hire_time IS NOT NULL
    AND TIMESTAMPDIFF(SECOND, hire_time, NOW()) >= 120
    """)

    mysql.connection.commit()

    
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT
            worker_photo,
            full_name,
            mobile,
            email,
            gender,
            age,
            state,
            district,
            city,
            skill,
            experience,
            expected_daily_wage,
            aadhar_card,
            worker_id,
            is_hired
        FROM worker_registration
    """)

    workerlist = cur.fetchall()
    cur.close()

    return render_template("owner_loginNow.html", workerlist=workerlist)
    


# ========================= store woner dashboard data in database ================================================

@app.route('/owner_profiledash_jobpost', methods=['POST'])
def owner_profiledash_jobpost():

    owner_email = session['owner_email']

    Job_Title = request.form['Job_Title']
    job_Location = request.form['job_Location']
    mobile_number = request.form['mobile_number']
    Salary = request.form['Salary']
    companyName = request.form['companyName']
    Job_Description = request.form['Job_Description']

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO owner_newjobpost
        (Job_Title, job_Location, mobile_number, Salary, company_name, Job_Description, owner_email)
        VALUES (%s,%s,%s,%s,%s,%s,%s)
    """, (
        Job_Title,
        job_Location,
        mobile_number,
        Salary,
        companyName,
        Job_Description,
        owner_email
    ))

    mysql.connection.commit()
    cur.close()

    return redirect('/owner_profiledash')



#=================================== owner Dashboard ================================================================

@app.route('/owner_profiledash')
def owner_profiledash():

    if 'owner_email' not in session:
        return redirect('/owner_login')

    owner_email = session['owner_email']

    cur = mysql.connection.cursor()

    # =========================
    # Owner Details
    # =========================
    cur.execute(
        "SELECT * FROM owner_registration WHERE email=%s",
        (owner_email,)
    )
    owner = cur.fetchone()



    # =========================
    # Owner Jobs
    # =========================
    cur.execute(
        "SELECT * FROM owner_newjobpost WHERE owner_email=%s",
        (owner_email,)
    )
    jobs = cur.fetchall()


    # =========================
    # Jobs Count
    # =========================
    cur.execute(
        "SELECT COUNT(*) FROM owner_newjobpost WHERE owner_email=%s",
        (owner_email,)
    )
    jobs_posted = cur.fetchone()[0]


    # =========================
    # Applicant Count
    # =========================
    cur.execute("""
        SELECT COUNT(w.apply_id)
        FROM worker_job_apply w
        INNER JOIN owner_newjobpost j
            ON w.job_id = j.job_id
        WHERE j.owner_email = %s
    """, (owner_email,))

    total_applicants = cur.fetchone()[0]


    cur.close()


    # =========================
    # Workers Hired Count
    # =========================

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT owner_id FROM owner_registration WHERE email=%s",
        (owner_email,)
    )

    owner_data = cur.fetchone()

    if owner_data:
        owner_id = owner_data[0]

        cur.execute("""
            SELECT COUNT(*)
            FROM owner_workerhire_by_id
            WHERE owner_id=%s
        """, (owner_id,))

        owner_workerhire_count = cur.fetchone()[0]

    else:
        owner_workerhire_count = 0

    cur.close()


    # =========================
    # Dashboard
    # =========================

    return render_template(
        "owner_profiledash.html",
        owner=owner,
        jobs=jobs,
        jobs_posted=jobs_posted,
        total_applicants=total_applicants,
        owner_workerhire_count=owner_workerhire_count
    )
#---------------------- detel post route only -------------------------------------------

@app.route("/delete_post", methods=["POST"])
def delete_post():
    job_id = request.form.get("job_id")

    cur = mysql.connection.cursor()
    cur.execute(
        "DELETE FROM owner_newjobpost WHERE job_id = %s",
        (job_id,)
    )
    mysql.connection.commit()
    cur.close()

    return redirect(url_for("owner_profiledash"))

#------------------------------------------- view hired worker details route --------------

@app.route("/worker_hired_list")
def worker_hired_list():

    cur = mysql.connection.cursor()

    try:

        # Login owner ka owner_id
        cur.execute(
            """
            SELECT owner_id
            FROM owner_registration
            WHERE email = %s
            """,
            (session.get("owner_email"),)
        )

        owner_result = cur.fetchone()

        if not owner_result:
            return "Owner not found. Please login again."

        owner_id = owner_result[0]

        # ==========================================
        # ONE WORKER = ONE RECORD
        # LATEST HIRING STATUS
        # ==========================================

        cur.execute("""
            SELECT
                h.workerHire_id,
                w.*,
                COALESCE(wh.status, 'pending') AS hiring_status

            FROM owner_workerhire_by_id h

            JOIN worker_registration w
                ON CAST(h.worker_id AS UNSIGNED) = w.worker_id

            LEFT JOIN worker_hiring wh
                ON CAST(wh.worker_id AS UNSIGNED) =
                   CAST(h.worker_id AS UNSIGNED)

                AND CAST(wh.owner_id AS UNSIGNED) =
                    CAST(h.owner_id AS UNSIGNED)

                AND wh.hire_id = (
                    SELECT MAX(wh2.hire_id)
                    FROM worker_hiring wh2
                    WHERE CAST(wh2.worker_id AS UNSIGNED) =
                          CAST(h.worker_id AS UNSIGNED)

                    AND CAST(wh2.owner_id AS UNSIGNED) =
                        CAST(h.owner_id AS UNSIGNED)
                )

            WHERE h.owner_id = %s

            AND h.workerHire_id = (
                SELECT MAX(h2.workerHire_id)
                FROM owner_workerhire_by_id h2
                WHERE h2.owner_id = h.owner_id
                AND h2.worker_id = h.worker_id
            )

            ORDER BY h.workerHire_id DESC

        """, (owner_id,))

        hired_workers = cur.fetchall()

        return render_template(
            "workers_hired_list.html",
            hired_workers=hired_workers
        )

    except Exception as e:

        return f"Hired workers data error: {e}"

    finally:

        cur.close()
        
        
#----------------------------------------------- counthire worker by owner -----------------------------

@app.route("/owner_dashboard")
def owner_dashboard():

    if "owner_email" not in session:
        return redirect(url_for("owner_login"))

    cur = mysql.connection.cursor()

    # Login owner ka owner_id
    cur.execute(
        "SELECT owner_id FROM owner_registration WHERE email=%s",
        (session["owner_email"],)
    )
    owner_id = cur.fetchone()[0]

    # Workers Hired Count
    cur.execute("""
        SELECT COUNT(*)
        FROM owner_workerhire_by_id
        WHERE owner_id=%s
    """, (owner_id,))
    owner_workerhire_count = cur.fetchone()[0]

    cur.close()

    return render_template(
        "owner_dashboard.html",
        owner_workerhire_count=owner_workerhire_count
    )


#------------------------------- delete hired worker route -----------------------------------------------------------------------

@app.route("/delete_hired_worker/<int:workerHire_id>")
def delete_hired_worker(workerHire_id):

    cur = mysql.connection.cursor()

    cur.execute(
        "DELETE FROM owner_workerhire_by_id WHERE workerHire_id=%s",
        (workerHire_id,)
    )

    mysql.connection.commit()
    cur.close()

    return redirect(url_for("worker_hired_list"))



#======================================= owner job posted count ========================================================

@app.route('/woner_job_post_showdata')
def woner_job_post_showdata():
    owner_email = session['owner_email']

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT COUNT(*)
        FROM owner_newjobpost
        WHERE owner_email=%s
    """, (owner_email,))

    jobs_posted = cur.fetchone()[0]

    cur.close()

    return render_template("owner_profiledash.html",jobs_posted=jobs_posted)


#------------------------------------applicants show page ------------------------------------------------

@app.route('/owner_applicants')
def owner_applicants():

    owner_email = session.get('owner_email')

    if not owner_email:
        return redirect("/owner_login")

    cur = mysql.connection.cursor(pymysql.cursors.DictCursor)

    cur.execute("""
        SELECT
            w.apply_id,
            w.worker_id,
            w.job_id,
            w.full_name,
            w.mobile_number,
            w.work_category,
            w.experience,
            w.expected_wage,
            w.current_location,
            w.message,
            w.status,
            w.applied_at,

            j.job_title,
            j.job_location,
            j.company_name

        FROM worker_job_apply AS w

        INNER JOIN owner_newjobpost AS j
            ON w.job_id = j.job_id

        WHERE j.owner_email = %s
        AND w.status = 'Pending'

        ORDER BY w.applied_at DESC
    """, (owner_email,))

    applicants = cur.fetchall()

    cur.close()

    return render_template(
        "owner_applicants.html",
        applicants=applicants
    )



#================================================ worker hire successful ===================================

@app.route("/worker_hire_successful", methods=["POST"])
def worker_hire_successful():

    cur = mysql.connection.cursor()

    try:

        # =====================================
        # OWNER LOGIN CHECK
        # =====================================

        owner_email = session.get("owner_email")

        if not owner_email:
            return "Please login as owner first."


        # =====================================
        # GET OWNER ID
        # =====================================

        cur.execute("""
            SELECT owner_id
            FROM owner_registration
            WHERE email = %s
        """, (owner_email,))

        owner = cur.fetchone()

        if not owner:
            return "Owner database me nahi mila."

        owner_id = owner[0]


        # =====================================
        # GET WORKER ID
        # =====================================

        worker_id = request.form.get("worker_id")

        if not worker_id:
            return "Worker ID nahi mila."


        # =====================================
        # CHECK WORKER
        # =====================================

        cur.execute("""
            SELECT worker_id, is_hired
            FROM worker_registration
            WHERE worker_id = %s
        """, (worker_id,))

        worker = cur.fetchone()

        if not worker:
            return "Worker database me nahi mila."

        # =====================================
        # OLD TABLE
        # owner_workerhire_by_id
        # =====================================

        cur.execute("""
            INSERT INTO owner_workerhire_by_id
            (
                worker_id,
                owner_id
            )
            VALUES
            (
                %s,
                %s
            )
        """, (
            worker_id,
            owner_id
        ))


        # =====================================
        # NEW TABLE
        # worker_hiring
        # =====================================

        cur.execute("""
            INSERT INTO worker_hiring
            (
                worker_id,
                owner_id,
                hire_date,
                status
            )
            VALUES
            (
                %s,
                %s,
                NOW(),
                %s
            )
        """, (
            worker_id,
            owner_id,
            "Hired"
        ))


        # =====================================
        # UPDATE WORKER
        # =====================================

        cur.execute("""
            UPDATE worker_registration
            SET
                is_hired = 1,
                hire_time = NOW()
            WHERE worker_id = %s
        """, (worker_id,))


        # =====================================
        # SAVE
        # =====================================

        mysql.connection.commit()


        # =====================================
        # SUCCESS PAGE
        # =====================================

        return render_template(
            "worker_hire_successful.html"
        )


    except Exception as e:

        mysql.connection.rollback()

        return f"Worker hiring failed: {e}"


    finally:

        cur.close()
        
        
#---------------------------------------------------accept button------------------------------------

@app.route("/accept-hiring/<int:hire_id>", methods=["POST"])
def accept_hiring(hire_id):

    worker_id = session.get("worker_id")

    if not worker_id:
        return "Please login as worker first."

    cur = mysql.connection.cursor()

    try:

        cur.execute("""
            UPDATE worker_hiring
            SET status = 'Accepted'
            WHERE hire_id = %s
            AND worker_id = %s
            AND status = 'Hired'
        """, (hire_id, worker_id))

        mysql.connection.commit()

    except Exception as e:

        mysql.connection.rollback()
        return f"Accept failed: {e}"

    finally:

        cur.close()

    return redirect(url_for("worker_hired_owners"))

#-----------------------------------------------------------reject button----------------------------

@app.route("/reject-hiring/<int:hire_id>", methods=["POST"])
def reject_hiring(hire_id):

    worker_id = session.get("worker_id")

    if not worker_id:
        return "Please login as worker first."

    cur = mysql.connection.cursor()

    try:

        cur.execute("""
            UPDATE worker_hiring
            SET status = 'Rejected'
            WHERE hire_id = %s
            AND worker_id = %s
            AND status = 'Hired'
        """, (hire_id, worker_id))

        mysql.connection.commit()

    except Exception as e:

        mysql.connection.rollback()
        return f"Reject failed: {e}"

    finally:

        cur.close()

    return redirect(url_for("worker_hired_owners"))



#------------------------------------------------------worker hired by owners------------------------------------------------

@app.route("/worker-hired-owners")
def worker_hired_owners():

    # Worker login se worker_id lena
    worker_id = session.get("worker_id")

    if not worker_id:
        return "Please login as worker first."

    cur = mysql.connection.cursor()

    try:

        # ==========================================
        # HIRED OWNER DETAILS
        # ==========================================

        cur.execute("""
            SELECT
                wh.hire_id,
                wh.worker_id,
                wh.owner_id,
                o.fullname,
                o.mobile,
                o.state,
                o.district,
                o.city,
                wh.hire_date,
                wh.status
            FROM worker_hiring AS wh

            LEFT JOIN owner_registration AS o
                ON wh.owner_id = o.owner_id

            WHERE wh.worker_id = %s

            ORDER BY wh.hire_date DESC
        """, (worker_id,))

        hired_owners = cur.fetchall()

        return render_template(
            "worker_hired_owners.html",
            hired_owners=hired_owners
        )

    except Exception as e:

        return f"Hired owner data error: {e}"

    finally:

        cur.close()



#==========================================================================================================

@app.route("/hire-workers")
def hire_workers():

    cur = mysql.connection.cursor()

    try:

        cur.execute("""
            SELECT
                worker_id,
                worker_photo,
                full_name,
                mobile,
                email,
                gender,
                age,
                state,
                district,
                city,
                skill,
                experience,
                expected_daily_wage,
                aadhar_card,
                registration_date,
                is_hired,
                hire_time
            FROM worker_registration
            ORDER BY worker_id DESC
        """)

        workers = cur.fetchall()

    finally:

        cur.close()


    return render_template(
        "hire_workers.html",
        workers=workers
    )


#-----------------------------------------------------------card_data------------------------------------

@app.route('/card_data', methods=['POST'])
def card_data():
    amount = request.form['amount']
    email = request.form['email']
    card_option = request.form['method']
    card_number = request.form['card_number']
    card_name = request.form['card_name']
    expiry_date = request.form['expiry_date']
    cvv = request.form['cvv']
           
    cur1 = mysql.connection.cursor()
    cur1.execute('''
                INSERT INTO owner_workerhire_payment
                (amount, email, card_option, card_number, card_name, expiry_date, cvv)
                VALUES(%s, %s, %s, %s, %s, %s, %s)
                ''', 
                (
                    amount, 
                    email, 
                    card_option, 
                    card_number, 
                    card_name, 
                    expiry_date, 
                    cvv
                )
            )
    mysql.connection.commit()
    cur1.close()
    
    return "ok"



# ============================================= owner payment OTP receive =======================================

@app.route('/owner_paymentOTP_receive', methods=['POST'])
def owner_paymentOTP_receive():

    owner_email = session.get("owner_email")

    if not owner_email:
        return "Owner not logged in"

    otpp = str(random.randint(100000, 999999))   # Route के अंदर

    session["payment_otp"] = otpp

    msg = Message(
        "Nirman Portal Payment OTP",
        sender=app.config['MAIL_USERNAME'],
        recipients=[owner_email]
    )

    msg.body = f"""
    Your Nirman Portal Payment OTP is: {otpp}

    Do not share this OTP with anyone.
    """

    mail.send(msg)
    return render_template("owner_paymentOTP_receive.html")



#===================================== worker Registration form filed ============================================    
    

@app.route('/worker_Register', methods=['GET', 'POST'])
def worker_Register():

    if request.method == 'POST':

        try:
            # Worker photo upload to Supabase
            worker_photo = request.files.get('worker_photo')

            photo_path = upload_to_supabase(
                file=worker_photo,
                bucket_name="worker-photos",
                folder_name="workers",
                is_public=True
            )

            # Worker details
            full_name = str(request.form['full_name'])
            mobile = str(request.form['mobile'])
            email = str(request.form['email'])
            gender = str(request.form['gender'])
            age = str(request.form['age'])
            state = str(request.form['state'])
            district = str(request.form['district'])
            city = str(request.form['city'])
            skill = str(request.form['skill'])
            experience = str(request.form['experience'])
            expected_daily_wage = str(request.form['expected_daily_wage'])

            # Aadhaar upload to PRIVATE Supabase bucket
            worker_aadhar = request.files.get('aadhaar_photo')

            workerAadhar_path = upload_to_supabase(
                file=worker_aadhar,
                bucket_name="worker-aadhaar",
                folder_name="aadhaar",
                is_public=False
            )

            # Save details in Aiven MySQL
            cur = mysql.connection.cursor()

            cur.execute("""
                INSERT INTO worker_registration
                (worker_photo, full_name, mobile, email, gender, age,
                state, district, city, skill, experience,
                expected_daily_wage, aadhar_card)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s,
                %s, %s, %s, %s)
            """, (
                photo_path,
                full_name,
                mobile,
                email,
                gender,
                age,
                state,
                district,
                city,
                skill,
                experience,
                expected_daily_wage,
                workerAadhar_path
            ))

            mysql.connection.commit()
            cur.close()

            return render_template(
                'worker_Registration_Successfull.html'
            )

        except Exception as e:
            mysql.connection.rollback()
            print("WORKER REGISTRATION ERROR:", e)
            return f"Registration failed: {str(e)}", 500

    return render_template('worker_Register.html')




#=============================    worker email on send password process =============================================

@app.route('/worker_login', methods=['GET', 'POST'])
def worker_sent_otp():

    if request.method == 'GET':
        return render_template('worker_login.html')

    worker_email = request.form.get('worker_email')

    cur = mysql.connection.cursor()
    cur.execute(
        "SELECT worker_id FROM worker_registration WHERE email=%s",
        (worker_email,)
    )
    worker = cur.fetchone()
    cur.close()

    if not worker:
        return render_template("worker_emailNotregister.html")

    otp = str(random.randint(100000, 999999))

    session['otp'] = otp
    session['worker_email'] = worker_email
    session['worker_id'] = worker[0]

    msg = Message(
        "Password Verification",
        sender=app.config['MAIL_USERNAME'],
        recipients=[worker_email]
    )

    msg.body = f"Your Nirman Portal Password is : {otp}"
    mail.send(msg)

    return render_template("worker_otp.html")



# ====================================== Worker OTP Verify ===================================================================

@app.route('/worker_otp', methods=['POST'])
def worker_otpR():

    Enter_otp = request.form.get("Enter_otp")

    if Enter_otp != session.get("otp"):
        return render_template("worker_invalid_pass.html", Enter_otp1=Enter_otp)

    return redirect('/worker_loginNow')



# ==================================== Worker Login Page =============================================================

@app.route('/worker_loginNow')
def worker_loginNow():

    if 'worker_id' not in session:
        return redirect('/worker_login')
    
    cur = mysql.connection.cursor()
    cur.execute('SELECT * FROM owner_newjobpost')
    jobs = cur.fetchall()
    cur.close()

    return render_template("worker_loginNow.html", job=jobs)



# ==================================== Worker Dashboard ===============================================================




@app.route('/worker_profilebtnopen')
def worker_profilebtnopen():

    worker_id = session.get('worker_id')

    if worker_id is None:
        return redirect('/worker_login')

    cur = mysql.connection.cursor()

    worker = None
    hired_owners = []
    aadhar_url = None

    try:
        # WORKER PROFILE
        cur.execute("""
            SELECT
                worker_id,
                worker_photo,
                full_name,
                mobile,
                email,
                gender,
                age,
                state,
                district,
                city,
                skill,
                experience,
                expected_daily_wage,
                aadhar_card,
                registration_date
            FROM worker_registration
            WHERE worker_id = %s
        """, (worker_id,))

        worker = cur.fetchone()

        if not worker:
            return "Worker database me nahi mila.", 404

        # PRIVATE AADHAAR SIGNED URL
        aadhar_path = worker[13]

        print("WORKER ID:", worker_id)
        print("AADHAAR PATH FROM MYSQL:", repr(aadhar_path))

        if aadhar_path:

            if supabase is None:
                raise Exception("Supabase configuration missing")

            try:
                aadhar_path = str(aadhar_path).replace("\\", "/").lstrip("/")

                # Remove bucket name if accidentally saved in path
                if aadhar_path.startswith("worker-aadhaar/"):
                    aadhar_path = aadhar_path[len("worker-aadhaar/"):]

                # Generate private signed URL
                result = supabase.storage.from_(
                    "worker-aadhaar"
                ).create_signed_url(aadhar_path, 300)

                print("SIGNED URL RESULT:", result)

                aadhar_url = (
                    result.get("signedURL")
                    or result.get("signedUrl")
                    or result.get("signed_url")
                )

            except Exception as e:
                print("AADHAAR SIGNED URL ERROR:", repr(e))
                aadhar_url = None

        # HIRED OWNER DETAILS
        cur.execute("""
            SELECT
                wh.hire_id,
                wh.worker_id,
                wh.owner_id,
                o.owner_photo,
                o.fullname,
                o.mobile,
                o.state,
                o.district,
                o.city,
                wh.hire_date,
                wh.status
            FROM worker_hiring AS wh
            INNER JOIN owner_registration AS o
                ON wh.owner_id = o.owner_id
            WHERE wh.worker_id = %s
            ORDER BY wh.hire_date DESC
        """, (worker_id,))

        hired_owners = cur.fetchall()

    except Exception as e:
        print("WORKER PROFILE ERROR:", repr(e))
        return "Profile loading failed", 500

    finally:
        cur.close()

    return render_template(
        "worker_profilebtnopen.html",
        worker=worker,
        hired_owners=hired_owners,
        aadhar_url=aadhar_url
    )



#======================================= request delete button ==============================================

@app.route('/delete_hiring/<int:hire_id>', methods=['POST'])
def delete_hiring(hire_id):

    worker_id = session.get('worker_id')

    # Worker login check
    if worker_id is None:
        return redirect('/worker_login')


    cur = mysql.connection.cursor()

    try:

        # ==========================================
        # DELETE ONLY CURRENT WORKER'S REQUEST
        # ==========================================

        cur.execute("""
            DELETE FROM worker_hiring
            WHERE hire_id = %s
            AND worker_id = %s
        """, (
            hire_id,
            worker_id
        ))


        mysql.connection.commit()


    except Exception as e:

        mysql.connection.rollback()

        return f"Database Error: {e}"


    finally:

        cur.close()


    # Back to worker profile
    return redirect('/worker_profilebtnopen')
# ==================================== Worker Update Profile ==========================================================

@app.route('/worker_edit_profile')
def worker_edit_profile():

    worker_id = session.get("worker_id")

    if worker_id is None:
        return redirect('/worker_login')

    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT
            worker_id,
            worker_photo,
            full_name,
            mobile,
            email,
            gender,
            age,
            state,
            district,
            city,
            skill,
            experience,
            expected_daily_wage,
            aadhar_card,
            registration_date
        FROM worker_registration
        WHERE worker_id=%s
    """, (worker_id,))
    worker = cur.fetchone()
    cur.close()

    return render_template("worker_edit_profile.html", worker=worker)    



#=========================== worker update profile ==============================================imp
   

@app.route('/worker_update_profile', methods=['POST'])
def worker_update_profile():

    worker_id = session.get("worker_id")

    if worker_id is None:
        return redirect('/worker_login')

    cur = None

    try:
        full_name = request.form['full_name']
        mobile = request.form['mobile']
        gender = request.form['gender']
        age = request.form['age']
        state = request.form['state']
        district = request.form['district']
        city = request.form['city']
        skill = request.form['skill']
        experience = request.form['experience']
        expected_daily_wage = request.form['expected_daily_wage']

        cur = mysql.connection.cursor()

        # Get existing file paths
        cur.execute("""
            SELECT worker_photo, aadhar_card
            FROM worker_registration
            WHERE worker_id=%s
        """, (worker_id,))

        old_data = cur.fetchone()

        if not old_data:
            return "Worker profile not found", 404

        worker_photo_path = old_data[0]
        aadhar_path = old_data[1]

        # Worker Photo Upload
        worker_photo = request.files.get("worker_photo")

        if worker_photo and worker_photo.filename:
            worker_photo_path = upload_to_supabase(
                file=worker_photo,
                bucket_name="worker-photos",
                folder_name="workers",
                is_public=True
            )

        # Aadhaar Upload (Private Bucket)
        aadhaar_photo = request.files.get("aadhaar_photo")

        if aadhaar_photo and aadhaar_photo.filename:
            aadhar_path = upload_to_supabase(
                file=aadhaar_photo,
                bucket_name="worker-aadhaar",
                folder_name="aadhaar",
                is_public=False
            )

        # Update Aiven MySQL
        cur.execute("""
            UPDATE worker_registration
            SET
                worker_photo=%s,
                full_name=%s,
                mobile=%s,
                gender=%s,
                age=%s,
                state=%s,
                district=%s,
                city=%s,
                skill=%s,
                experience=%s,
                expected_daily_wage=%s,
                aadhar_card=%s
            WHERE worker_id=%s
        """, (
            worker_photo_path,
            full_name,
            mobile,
            gender,
            age,
            state,
            district,
            city,
            skill,
            experience,
            expected_daily_wage,
            aadhar_path,
            worker_id
        ))

        mysql.connection.commit()

        return redirect('/worker_profilebtnopen')

    except Exception as e:
        mysql.connection.rollback()
        print("WORKER PROFILE UPDATE ERROR:", e)
        return "Profile update failed", 500

    finally:
        if cur:
            cur.close()
    

    

# ============================================ worker applay button click to open applay form ==============================    

@app.route('/worker_applaybtn', methods=['POST'])
def worker_applaybtn1():

    # Logged-in worker ka ID
    worker_id = session.get("worker_id")

    # Worker login nahi hai
    if not worker_id:
        return redirect("/worker_login")

    # Job ID
    job_id = request.form.get('job_id')

    # Application details
    full_name = request.form.get('full_name')
    mobile_number = request.form.get('mobile_number')
    work_category = request.form.get('work_category')
    experience = request.form.get('experience')
    expected_wage = request.form.get('expected_wage')
    current_location = request.form.get('current_location')
    message = request.form.get('message')

    cur = mysql.connection.cursor()

    cur.execute("""
        INSERT INTO worker_job_apply
        (
            worker_id,
            job_id,
            full_name,
            mobile_number,
            work_category,
            experience,
            expected_wage,
            current_location,
            message,
            status,
            applied_at
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, 'Pending', NOW())
    """, (
        worker_id,
        job_id,
        full_name,
        mobile_number,
        work_category,
        experience,
        expected_wage,
        current_location,
        message
    ))

    mysql.connection.commit()
    cur.close()

    return render_template("worker_applyed_successful.html")
#--------------------------------------------------------------------------------------------

@app.route('/worker_applay')
def worker_applay():

    job_id = request.args.get('job_id')

    if not job_id:
        return "Error: Job ID nahi mila"

    print("JOB ID:", job_id)

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            job_id,
            job_Title,
            job_Location,
            mobile_number,
            Salary,
            company_name,
            Job_Description,
            owner_email,
            posted_at
        FROM owner_newjobpost
        WHERE job_id = %s
    """, (job_id,))

    job = cursor.fetchone()

    cursor.close()

    if not job:
        return "Error: Job nahi mili"

    print("JOB DATA:", job)

    return render_template(
        "worker_applaybtn.html",
        job=job
    )   
   
#-----------------------------------------worker_applied_jobs--------------------------------

@app.route("/worker_applied_jobs")
def worker_applied_jobs():

    # Logged-in worker ka ID
    worker_id = session.get("worker_id")

    # Worker login nahi hai
    if not worker_id:
        return redirect("/worker_login")

    cursor = mysql.connection.cursor(pymysql.cursors.DictCursor)

    query = """
        SELECT
            a.apply_id,
            a.worker_id,
            a.job_id,
            a.full_name,
            a.mobile_number,
            a.work_category,
            a.experience,
            a.expected_wage,
            a.current_location,
            a.message,
            a.status,
            a.applied_at,

            j.job_title,
            j.company_name,
            j.job_location

        FROM worker_job_apply AS a

        INNER JOIN owner_newjobpost AS j
            ON a.job_id = j.job_id

        WHERE a.worker_id = %s

        ORDER BY a.apply_id DESC
    """

    cursor.execute(query, (worker_id,))

    applications = cursor.fetchall()

    cursor.close()

    return render_template(
        "worker_applied_jobs.html",
        applications=applications
    )    
#---------------------------reject_worker by owner ----------------------------------------

@app.route('/reject_worker', methods=['POST'])
def reject_worker():

    apply_id = request.form.get('apply_id')

    if not apply_id:
        return "Application ID missing"

    owner_email = session.get('owner_email')

    if not owner_email:
        return redirect('/owner_login')

    cur = mysql.connection.cursor(pymysql.cursors.DictCursor)

    try:

        # Check application belongs to this owner
        cur.execute("""
            SELECT
                w.apply_id,
                w.status,
                j.owner_email
            FROM worker_job_apply AS w

            INNER JOIN owner_newjobpost AS j
                ON w.job_id = j.job_id

            WHERE w.apply_id = %s
            AND j.owner_email = %s
        """, (apply_id, owner_email))

        application = cur.fetchone()

        if not application:
            cur.close()
            return "Application not found or unauthorized"


        # Already processed
        if application['status'] != 'Pending':
            cur.close()
            return "Application already processed"


        # --------------------------------
        # Reject application
        # --------------------------------

        cur.execute("""
            UPDATE worker_job_apply
            SET status = 'Rejected'
            WHERE apply_id = %s
        """, (apply_id,))


        mysql.connection.commit()

        cur.close()

        # Owner applicant list
        return redirect('/owner_applicants')


    except Exception as e:

        mysql.connection.rollback()
        cur.close()

        print("REJECT ERROR:", e)

        return "Reject failed"
    
#------------------------------------------------hire worker by owner ------------------------------
@app.route('/hire_worker', methods=['POST'])
def hire_worker():

    apply_id = request.form.get('apply_id')

    if not apply_id:
        return "Application ID missing"

    # Logged-in owner
    owner_email = session.get('owner_email')

    if not owner_email:
        return redirect('/owner_login')

    cur = mysql.connection.cursor(pymysql.cursors.DictCursor)

    try:

        # ==========================================
        # 1. Application details + owner verification
        # ==========================================

        cur.execute("""
            SELECT
                w.apply_id,
                w.worker_id,
                w.job_id,
                w.status,
                j.owner_email
            FROM worker_job_apply AS w

            INNER JOIN owner_newjobpost AS j
                ON w.job_id = j.job_id

            WHERE w.apply_id = %s
            AND j.owner_email = %s
        """, (apply_id, owner_email))

        application = cur.fetchone()

        if not application:
            cur.close()
            return "Application not found or unauthorized"


        # ==========================================
        # 2. Already hired check
        # ==========================================

        if application['status'] == 'Accepted':
            cur.close()
            return "Worker already hired"


        worker_id = application['worker_id']


        # ==========================================
        # 3. Owner ID email se find karo
        # ==========================================

        cur.execute("""
            SELECT owner_id
            FROM owner_registration
            WHERE email = %s
        """, (owner_email,))

        owner = cur.fetchone()

        if not owner:
            cur.close()
            return "Owner not found"


        owner_id = owner['owner_id']


        # ==========================================
        # 4. Hire table mein save
        # ==========================================

        cur.execute("""
            INSERT INTO owner_workerhire_by_id
            (
                worker_id,
                owner_id
            )
            VALUES (%s, %s)
        """, (
            worker_id,
            owner_id
        ))


        # ==========================================
        # 5. Application status Accepted
        # ==========================================

        cur.execute("""
            UPDATE worker_job_apply
            SET status = 'Accepted'
            WHERE apply_id = %s
        """, (apply_id,))


        # ==========================================
        # 6. Save
        # ==========================================

        mysql.connection.commit()

        cur.close()

        # Owner applicants page par wapas
        return redirect('/owner_applicants')


    except Exception as e:

        mysql.connection.rollback()
        cur.close()

        print("HIRE ERROR:", e)

        return "Hire failed"
    
        
# ========================================================================================================================   

@app.route('/applay_successful')
def applay_successful():
    return render_template('applay_successful.html')

@app.route('/worker_profile')
def worker_profile():
                return render_template('worker_profilebtnopen.html')
                return render_template('owner_edit_profile.html')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)