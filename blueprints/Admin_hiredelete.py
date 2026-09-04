from flask import Blueprint, redirect, url_for
from database import mysql

Admin_hiredelete = Blueprint(
    'Admin_hiredelete',
    __name__,
    url_prefix='/Admin_hiredelete'
)


@Admin_hiredelete.route('/<int:apply_id>', methods=['POST'])
def admin_hiredelete(apply_id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        "DELETE FROM worker_job_apply WHERE apply_id=%s",
        (apply_id,)
    )

    mysql.connection.commit()
    cursor.close()

    return redirect(
        url_for('Admin_appliedjoblist.admin_appliedjoblist')
    )