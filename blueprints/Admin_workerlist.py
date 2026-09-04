from flask import Blueprint, render_template, redirect, url_for, flash
from database import mysql


Admin_workerlist = Blueprint(
    "Admin_workerlist",
    __name__,
    url_prefix="/Admin_workerlist"
)


# ================= WORKER LIST =================

@Admin_workerlist.route("/")
def adminworkerlist():

    cur = mysql.connection.cursor()

    # Total workers
    cur.execute("""
        SELECT COUNT(*)
        FROM worker_registration
    """)

    total_worker = cur.fetchone()[0]


    # Worker details
    # FIX: 'is_hired' added at the end (index 14) so the template's
    # STATUS column reads real DB data instead of an out-of-range
    # (silently blank/Undefined) index. Table has no 'status' column
    # — 'is_hired' (0/1) is used instead.
    cur.execute("""
        SELECT
            worker_id,
            worker_photo,
            full_name,
            mobile,
            email,
            gender,
            age,
            state,
            district,
            city,
            skill,
            experience,
            expected_daily_wage,
            registration_date,
            is_hired
        FROM worker_registration
        ORDER BY worker_id DESC
    """)

    workers = cur.fetchall()

    cur.close()


    return render_template(
        "AdminCRM/Admin_workerlist.html",
        workers=workers,
        total_worker=total_worker
    )


# ================= TOGGLE HIRE STATUS =================

@Admin_workerlist.route("/toggle_hire/<int:worker_id>", methods=["POST"])
def toggle_hire(worker_id):

    cur = mysql.connection.cursor()

    try:

        # flip is_hired: 0 -> 1, 1 -> 0
        cur.execute("""
            UPDATE worker_registration
            SET is_hired = NOT is_hired
            WHERE worker_id = %s
        """, (worker_id,))

        mysql.connection.commit()

        flash(
            "Worker hire status updated.",
            "success"
        )

    except Exception as e:

        mysql.connection.rollback()

        flash(
            f"Status update failed: {e}",
            "error"
        )

    finally:

        cur.close()


    return redirect(
        url_for("Admin_workerlist.adminworkerlist")
    )


# ================= DELETE WORKER =================

@Admin_workerlist.route("/delete/<int:worker_id>", methods=["POST"])
def delete_worker(worker_id):

    cur = mysql.connection.cursor()

    try:

        cur.execute("""
            DELETE FROM worker_registration
            WHERE worker_id = %s
        """, (worker_id,))

        mysql.connection.commit()

        flash(
            "Worker deleted successfully.",
            "success"
        )

    except Exception as e:

        mysql.connection.rollback()

        flash(
            f"Worker delete failed: {e}",
            "error"
        )

    finally:

        cur.close()


    return redirect(
        url_for("Admin_workerlist.adminworkerlist")
    ) #our ye is ka route hai