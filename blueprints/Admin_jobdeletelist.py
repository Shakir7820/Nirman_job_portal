from flask import Blueprint, redirect, url_for
from database import mysql

Admin_jobdeletelist = Blueprint(
    'admin_jobdeletelist',
    __name__,
    url_prefix='/Admin_jobcountlist'
)


@Admin_jobdeletelist.route(
    "/delete_job/<int:job_id>",
    methods=['POST']
)
def admin_deletejob(job_id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM owner_newjobpost WHERE job_id=%s",
        (job_id,)
    )

    mysql.connection.commit()
    cursor.close()

    return redirect(
    url_for('Admin_jobcountlist.admin_jobcountlist')
)