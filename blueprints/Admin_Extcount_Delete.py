from flask import Blueprint, request, redirect, url_for
from flask import render_template
from database import mysql

Admin_Extcount_Delete = Blueprint(
    "Admin_Extcount_Delete",
    __name__,
    url_prefix="/Admin_Extcount_Delete"
)


@Admin_Extcount_Delete.route('/', methods=['POST'])
def admin_extcount_delete():

    con_id = request.form['id']

    cursor = mysql.connection.cursor()

    # Delete
    cursor.execute(
        "DELETE FROM contact_us WHERE contact_id=%s",
        (con_id,)
    )

    mysql.connection.commit()
    cursor.close()

    return redirect(
        url_for(
            'Admin_countExternalwork.admin_countExternalwork'
        )
    )
    
    
