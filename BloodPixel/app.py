from dotenv import load_dotenv

load_dotenv()
import os
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "bloodpixel-dev-secret")
app.config["JSON_SORT_KEYS"] = False

def get_db():
    db_config = {
        "host": os.getenv("DB_HOST", "localhost"),
        "port": int(os.getenv("DB_PORT", "3306")),
        "user": os.getenv("DB_USER", "root"),
        "password": os.getenv("DB_PASSWORD", ""),
        "database": os.getenv("DB_NAME", "bloodpixel_db")
    }

    ca_path = os.getenv("DB_SSL_CA")

    if ca_path:
        db_config.update({
            "ssl_ca": ca_path,
            "ssl_verify_cert": True,
            "ssl_verify_identity": True
        })

    return mysql.connector.connect(**db_config)
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if (username == os.getenv("ADMIN_USERNAME")
                and password == os.getenv("ADMIN_PASSWORD")):
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))

        return "Invalid username or password", 401

    return render_template("admin_login.html")

@app.route("/admin/dashboard")
def admin_dashboard():
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        # Pending donors
        cursor.execute("""
            SELECT
                donor_id,
                full_name AS name,
                full_name,
                blood_group,
                city,
                area,
                CONCAT_WS(', ', NULLIF(area,''), NULLIF(city,'')) AS location,
                availability,
                is_verified
            FROM donors
            WHERE is_verified = 0
            ORDER BY donor_id DESC
        """)
        donors = cursor.fetchall()

        # All donors
        cursor.execute("""
            SELECT
                donor_id,
                full_name AS name,
                full_name,
                blood_group,
                city,
                area,
                CONCAT_WS(', ', NULLIF(area,''), NULLIF(city,'')) AS location,
                phone,
                availability,
                is_verified
            FROM donors
            ORDER BY donor_id DESC
        """)
        all_donors = cursor.fetchall()

        # Verified donors
        cursor.execute("""
            SELECT
                donor_id,
                full_name AS name,
                full_name,
                blood_group,
                city,
                area,
                CONCAT_WS(', ', NULLIF(area,''), NULLIF(city,'')) AS location,
                availability
            FROM donors
            WHERE is_verified = 1
            ORDER BY donor_id DESC
        """)
        verified_list = cursor.fetchall()

        # Emergency requests
        cursor.execute("""
            SELECT
                request_id,
                patient_name AS name,
                patient_name,
                blood_group,
                city,
                hospital_name,
                CONCAT_WS(', ', NULLIF(hospital_name,''), NULLIF(city,'')) AS location,
                units,
                urgency,
                status
            FROM blood_requests
            ORDER BY request_id DESC
        """)
        requests_list = cursor.fetchall()

        # Dashboard statistics
        cursor.execute("SELECT COUNT(*) AS total FROM donors")
        total_donors = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors WHERE is_verified = 1
        """)
        verified_donors = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors WHERE is_verified = 0
        """)
        pending_donors_count = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS total FROM blood_requests")
        total_requests = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donor_contact_requests
        """)
        total_contact_requests = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donor_contact_requests
            WHERE status = 'Pending'
        """)
        pending_contact_requests = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donor_contact_requests
            WHERE status = 'Completed'
        """)
        completed_contact_requests = cursor.fetchone()["total"]

        cursor.close()

        return render_template(
            "admin_dashboard.html",
            donors=donors,
            all_donors=all_donors,
            verified_list=verified_list,
            requests_list=requests_list,
            total_donors=total_donors,
            verified_donors=verified_donors,
            pending_donors=pending_donors_count,
            total_requests=total_requests,
            total_contact_requests=total_contact_requests,
            pending_contact_requests=pending_contact_requests,
            completed_contact_requests=completed_contact_requests
        )

    except Error as e:
        print("Dashboard database error:", e)
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()
@app.route("/admin/update-availability/<int:donor_id>", methods=["POST"])
def update_availability(donor_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    availability = request.form.get("availability")

    if availability not in ["Available", "Unavailable"]:
        return "Invalid availability", 400

    conn = None

    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE donors
            SET availability = %s
            WHERE donor_id = %s
        """, (availability, donor_id))

        conn.commit()
        cursor.close()

        return redirect(url_for("admin_dashboard"))

    except Error as e:
        print("Availability update error:", e)
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()
@app.route("/admin/logout")
def admin_logout():
    session.clear()
    return redirect(url_for("admin_login"))
@app.route("/admin/approve/<int:donor_id>", methods=["POST"])
def approve_donor(donor_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE donors SET is_verified = 1 WHERE donor_id = %s",
            (donor_id,)
        )

        conn.commit()
        cursor.close()

        return redirect(url_for("admin_dashboard"))

    except Error:
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()

@app.route("/admin/update-request/<int:request_id>", methods=["POST"])
def update_request(request_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    status = request.form.get("status")

    if status not in ["Pending", "In Progress", "Fulfilled"]:
        return "Invalid status", 400

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "UPDATE blood_requests SET status = %s WHERE request_id = %s",
            (status, request_id)
        )

        conn.commit()
        cursor.close()

        return redirect(url_for("admin_dashboard"))

    except Error as e:
        print("Request update error:", e)
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()
            
@app.route("/admin/reject/<int:donor_id>", methods=["POST"])
def reject_donor(donor_id):
    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM donors WHERE donor_id = %s AND is_verified = 0",
            (donor_id,)
        )

        conn.commit()
        cursor.close()

        return redirect(url_for("admin_dashboard"))

    except Error:
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()

@app.route("/")
def home():
    return render_template("index.html")

@app.get("/api/donors")
def search_donors():
    blood = request.args.get("blood", "").strip()
    city = request.args.get("city", "").strip()
    if blood and blood not in {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}:
        return jsonify({"error": "Invalid blood group"}), 400

    sql = """
        SELECT donor_id, full_name, blood_group, city, area, availability
        FROM donors
        WHERE is_verified = 1 AND availability = 'Available'
    """
    params = []
    if blood:
        sql += " AND blood_group = %s"
        params.append(blood)
    if city:
        sql += " AND (city LIKE %s OR area LIKE %s)"
        params.extend([f"%{city}%", f"%{city}%"])
    sql += " ORDER BY created_at DESC LIMIT 50"

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(sql, tuple(params))
        rows = cursor.fetchall()
        return jsonify({"donors": rows})
    except Error:
        return jsonify({"error": "Database is unavailable. Check MySQL settings."}), 500
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

@app.post("/api/donors")
def register_donor():
    data = request.get_json(silent=True) or {}
    name = str(data.get("name", "")).strip()
    blood = str(data.get("blood_group", "")).strip()
    city = str(data.get("city", "")).strip()
    area = str(data.get("area", "")).strip()
    phone = str(data.get("phone", "")).strip()
    consent = data.get("consent") is True

    valid_groups = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
    if not name or not city or not phone or blood not in valid_groups or not consent:
        return jsonify({"error": "Complete all required fields and provide consent."}), 400
    if len(name) > 100 or len(city) > 100 or len(area) > 100 or len(phone) > 20:
        return jsonify({"error": "One or more fields are too long."}), 400

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO donors
               (full_name, blood_group, city, area, phone, availability, is_verified)
               VALUES (%s, %s, %s, %s, %s, 'Available', 0)""",
            (name, blood, city, area, phone)
        )
        conn.commit()
        return jsonify({
            "message": "Registration submitted. An administrator must verify the donor before the listing appears in search."
        }), 201
    except Error:
        return jsonify({"error": "Could not save donor registration. Check database connection."}), 500
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
@app.post("/api/contact-requests")
def create_contact_request():

    data = request.get_json(silent=True) or {}

    donor_id = data.get("donor_id")
    name = str(data.get("requester_name", "")).strip()
    phone = str(data.get("requester_phone", "")).strip()
    message = str(data.get("message", "")).strip()

    if not name or not phone or not donor_id:
        return jsonify({"error": "Please complete all required fields."}), 400

    try:
        donor_id = int(donor_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid donor."}), 400

    conn = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT donor_id
            FROM donors
            WHERE donor_id = %s
            AND is_verified = 1
            AND availability = 'Available'
        """, (donor_id,))

        donor = cursor.fetchone()

        if not donor:
            return jsonify({"error": "Donor is not available."}), 404

        cursor.execute("""
            INSERT INTO donor_contact_requests
            (donor_id, requester_name, requester_phone, message)
            VALUES (%s, %s, %s, %s)
        """, (donor_id, name, phone, message))

        conn.commit()

        return jsonify({
            "message": "Contact request submitted successfully."
        }), 201

    except Error as e:
        print("Contact request error:", e)
        return jsonify({"error": "Could not submit contact request."}), 500

    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

@app.post("/api/requests")
def create_blood_request():
    data = request.get_json(silent=True) or {}
    name = str(data.get("patient_name", "")).strip()
    blood = str(data.get("blood_group", "")).strip()
    city = str(data.get("city", "")).strip()
    hospital = str(data.get("hospital_name", "")).strip()
    units = data.get("units")
    urgency = str(data.get("urgency", "Urgent")).strip()
    valid_groups = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
    try:
        units = int(units)
    except (TypeError, ValueError):
        units = 0
    if not name or not city or not hospital or blood not in valid_groups or not 1 <= units <= 20:
        return jsonify({"error": "Please complete all fields with valid values."}), 400
    if urgency not in {"Urgent", "Within 24 hours", "Planned"}:
        urgency = "Urgent"

    conn = None
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO blood_requests
               (patient_name, blood_group, city, hospital_name, units, urgency, status)
               VALUES (%s, %s, %s, %s, %s, %s, 'Pending')""",
            (name, blood, city, hospital, units, urgency)
        )
        conn.commit()
        return jsonify({"message": "Request saved. Please contact the hospital or a licensed blood bank directly for urgent needs."}), 201
    except Error:
        return jsonify({"error": "Could not save request. Check database connection."}), 500
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()

@app.get("/admin/contact-requests")
def admin_contact_requests():

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                cr.request_id,
                cr.requester_name,
                cr.requester_phone,
                cr.message,
                cr.status,
                cr.created_at,
                d.full_name AS donor_name,
                d.blood_group
            FROM donor_contact_requests cr
            JOIN donors d ON cr.donor_id = d.donor_id
            ORDER BY cr.request_id DESC
        """)

        requests = cursor.fetchall()

        return jsonify({"requests": requests})

    except Error:
        return jsonify({"error": "Could not load contact requests."}), 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

@app.post("/admin/update-contact-request/<int:request_id>")
def update_contact_request(request_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    status = request.form.get("status")

    if status not in {"Pending", "Contacted", "Completed"}:
        return "Invalid status", 400

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute("""
            UPDATE donor_contact_requests
            SET status = %s
            WHERE request_id = %s
        """, (status, request_id))

        conn.commit()

        return redirect(url_for("admin_dashboard"))

    except Error:
        return "Could not update contact request.", 500

    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

if __name__ == "__main__":
    app.run(debug=True)
