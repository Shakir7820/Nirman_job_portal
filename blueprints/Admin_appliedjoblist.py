from flask import Blueprint, render_template
from database import mysql

Admin_appliedjoblist = Blueprint(
    'Admin_appliedjoblist',
    __name__,
    url_prefix='/Admin_appliedjoblist'
)


@Admin_appliedjoblist.route('/')
def admin_appliedjoblist():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            apply_id,
            worker_id,
            job_id,
            full_name,
            mobile_number,
            work_category,
            experience,
            expected_wage,
            current_location,
            message,
            applied_at,
            status
        FROM worker_job_apply
        ORDER BY applied_at DESC
    """)

    AppliedJobs = cursor.fetchall()

    cursor.close()

    return render_template(
        "AdminCRM/Admin_appliedjoblist.html",
        AppliedJobs=AppliedJobs
    )