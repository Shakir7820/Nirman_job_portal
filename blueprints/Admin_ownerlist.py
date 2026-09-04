from flask import Blueprint, render_template, redirect, url_for
from database import mysql


Admin_ownerlist = Blueprint(
    "Admin_ownerlist",
    __name__,
    url_prefix="/Admin_ownerlist"
)


# ================= OWNER LIST =================

@Admin_ownerlist.route("/")
def adminownerlist():

    cursor = mysql.connection.cursor()

    # Total Owners
    cursor.execute("SELECT COUNT(*) FROM owner_registration")
    total_owner = cursor.fetchone()[0]

    # Owner Data
    cursor.execute("SELECT * FROM owner_registration")
    owners = cursor.fetchall()

    cursor.close()

    return render_template(
        "AdminCRM/Admin_ownerlist.html",
        owners=owners,
        total_owner1=total_owner
    )


# ================= DELETE OWNER =================

@Admin_ownerlist.route("/delete/<int:owner_id>", methods=["POST"])
def delete_owner(owner_id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM owner_registration WHERE owner_id = %s",
        (owner_id,)
    )

    mysql.connection.commit()

    cursor.close()

    return redirect(url_for("Admin_ownerlist.adminownerlist"))