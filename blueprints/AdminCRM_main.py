from flask import Blueprint, render_template
from database import mysql


AdminCRM = Blueprint(
    "AdminCRM",
    __name__,
    url_prefix="/AdminCRM"
)


@AdminCRM.route("/")
def admincrm():

    cursor = mysql.connection.cursor()

    # Total Workers
    cursor.execute("""
        SELECT COUNT(*)
        FROM worker_registration
    """)
    total_worker = cursor.fetchone()[0]

    # Total Owners
    cursor.execute("""
        SELECT COUNT(*)
        FROM owner_registration
    """)
    total_owner = cursor.fetchone()[0]

    # Total Jobs
    cursor.execute("""
        SELECT COUNT(*)
        FROM owner_newjobpost
    """)
    active_job = cursor.fetchone()[0]

    # Total Hired Workers
    cursor.execute("""
        SELECT COUNT(*)
        FROM owner_workerhire_by_id
    """)
    hired_worker = cursor.fetchone()[0]
    
    
    # Total Applied Jobs
    cursor.execute("""
        SELECT COUNT(*)
        FROM worker_job_apply
    """)
    applied_job = cursor.fetchone()[0]
    
    # External Work count
    cursor.execute("SELECT COUNT(*) FROM contact_us")
    ExternalWorkCount = cursor.fetchone()[0]
    cursor.close()
    

    return render_template(
        "AdminCRM/AdminCRM_main.html",
        total_worker1=total_worker,
        total_owner1=total_owner,
        active_job1=active_job,
        hired_worker1=hired_worker,
        applied_job1 = applied_job,
        ExternalWorkCount=ExternalWorkCount
    )
    

    