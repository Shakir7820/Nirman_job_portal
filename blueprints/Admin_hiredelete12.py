from flask import Blueprint, redirect, url_for
from database import mysql

Admin_hiredelete12 = Blueprint(
    'Admin_hiredelete12',
    __name__,
    url_prefix='/Admin_hiredelete12'
)


@Admin_hiredelete12.route('/<int:workerHire_id>', methods=['POST'])
def admin_hiredelete12(workerHire_id):

    cursor = mysql.connection.cursor()

    cursor.execute(
        """
        DELETE FROM owner_workerhire_by_id
        WHERE workerHire_id=%s
        """,
        (workerHire_id,)
    )

    mysql.connection.commit()
    cursor.close()

    return redirect(
        url_for('Admin_hiredworkerlist.admin_hiredworkerlist')
    )