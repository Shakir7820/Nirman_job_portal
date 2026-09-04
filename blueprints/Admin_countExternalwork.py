from flask import Blueprint, render_template
from database import mysql

Admin_countExternalwork = Blueprint(
    'Admin_countExternalwork',
    __name__,
    url_prefix="/Admin_countExternalwork"
)


@Admin_countExternalwork.route('/')
def admin_countExternalwork():

    cursor = mysql.connection.cursor()

    # External Work data
    cursor.execute("SELECT * FROM contact_us")
    ExternalWork = cursor.fetchall()
    cursor.close()

    return render_template(
        "AdminCRM/Admin_countExternalwork.html",
        ExternalWork=ExternalWork
    )