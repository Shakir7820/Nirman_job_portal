from flask import Blueprint, render_template
from database import mysql
from flask import url_for
from flask import redirect

Admin_jobcountlist = Blueprint('Admin_jobcountlist',__name__, url_prefix='/Admin_jobcountlist')


@Admin_jobcountlist.route('/')
def admin_jobcountlist():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            job_id,
            Job_Title,
            job_Location,
            company_name,
            mobile_number,
            Salary
        FROM owner_newjobpost
        ORDER BY job_id DESC
    """)
    jobs = cursor.fetchall()
    
    cursor.close()

    return render_template(
        'AdminCRM/Admin_jobcountlist.html',
        jobs=jobs
    )
    
