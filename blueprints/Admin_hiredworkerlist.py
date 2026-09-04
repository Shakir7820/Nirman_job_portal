from flask import Blueprint, render_template
from database import mysql

Admin_hiredworkerlist = Blueprint(
    'Admin_hiredworkerlist',
    __name__,
    url_prefix='/Admin_hiredworkerlist'
)


@Admin_hiredworkerlist.route('/')
def admin_hiredworkerlist():

    cursor = mysql.connection.cursor()

    cursor.execute("""
        SELECT
            workerHire_id,
            worker_id,
            owner_id
        FROM owner_workerhire_by_id
        ORDER BY workerHire_id DESC
    """)

    HiredWorkers = cursor.fetchall()

    cursor.close()

    return render_template(
        "AdminCRM/Admin_hiredworkerlist.html",
        HiredWorkers=HiredWorkers
    )