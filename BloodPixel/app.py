import base64
from werkzeug.utils import secure_filename
from html import escape
from dotenv import load_dotenv

load_dotenv()
import json
import urllib.request
import urllib.error
import html
import os
import re
import mysql.connector

from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session, redirect, url_for, Response
from werkzeug.utils import secure_filename
from mysql.connector import Error

load_dotenv()

print("DB_HOST:", os.getenv("DB_HOST"))
print("DB_PORT:", os.getenv("DB_PORT"))
print("DB_USER:", os.getenv("DB_USER"))
print("DB_NAME:", os.getenv("DB_NAME"))

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "bloodpixel-dev-secret")
app.config["JSON_SORT_KEYS"] = False

# Resend email configuration. Use onboarding@resend.dev for initial testing;
# production delivery to arbitrary recipients requires a verified sending domain.
SL_API_KEY = os.getenv("SL_API_KEY", "")
SL_FROM = os.getenv("SL_FROM", "")


print("ADMIN EMAIL CONFIGURED:", bool(os.getenv("ADMIN_EMAIL")))




def valid_email(value):
    value = str(value or "").strip()
    return len(value) <= 255 and bool(re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value))


def send_email(to_email, subject, html_body, attachments=None):
    """Send BloodPixel notifications through Sendliberty."""

    if not SL_API_KEY or not SL_FROM:
        print("Sendliberty error: API key or sender is missing.")
        return False

    if not valid_email(to_email):
        print("Sendliberty error: Invalid recipient email.")
        return False

    text_body = re.sub(r"<[^>]+>", " ", html_body)
    text_body = html.unescape(text_body)
    text_body = re.sub(r"\s+", " ", text_body).strip()

    payload = {
        "from": SL_FROM,
        "to": to_email,
        "subject": subject,
        "html": html_body,
        "text": text_body
    }

    if attachments:
        payload["attachments"] = attachments

    req = urllib.request.Request(
        "https://sendliberty.com/api/send",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {SL_API_KEY}",
            "Content-Type": "application/json",
            "Origin": os.getenv("SL_ORIGIN", "http://127.0.0.1:5000")
        },
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as response:
            result = response.read().decode("utf-8")
            print("Sendliberty success:", result)
            return True

    except urllib.error.HTTPError as exc:
        error = exc.read().decode("utf-8", errors="replace")
        print("Sendliberty HTTP error:", exc.code, error)
        return False

    except Exception as exc:
        print("Sendliberty connection error:", exc)
        return False


def email_layout(title, body, subtitle="Connecting lives through blood donation"):
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>BloodPixel</title>
    </head>

    <body style="
        margin:0;
        padding:0;
        background-color:#f1f5f9;
        font-family:Arial,Helvetica,sans-serif;
        color:#1e293b;
    ">

        <div style="
            display:none;
            max-height:0;
            overflow:hidden;
            opacity:0;
        ">
            {subtitle}
        </div>

        <table width="100%" cellpadding="0" cellspacing="0"
               style="background:#f1f5f9;padding:35px 12px;">

            <tr>
                <td align="center">

                    <table width="100%" cellpadding="0" cellspacing="0"
                           style="
                               max-width:620px;
                               background:#ffffff;
                               border-radius:18px;
                               overflow:hidden;
                               box-shadow:0 8px 30px rgba(15,23,42,0.08);
                           ">

                        <!-- HEADER -->
                        <tr>
                            <td style="
                                background:#101827;
                                padding:30px 35px;
                                text-align:center;
                            ">

                                <div style="
                                    font-size:30px;
                                    font-weight:800;
                                    color:#ffffff;
                                    letter-spacing:-1px;
                                ">
                                    🩸 Blood<span style="color:#ff5263;">Pixel</span>
                                </div>

                                <p style="
                                    color:#cbd5e1;
                                    font-size:13px;
                                    margin:9px 0 0;
                                    letter-spacing:1px;
                                ">
                                    EVERY DROP MAKES A DIFFERENCE
                                </p>

                            </td>
                        </tr>

                        <!-- RED ACCENT -->
                        <tr>
                            <td style="
                                height:5px;
                                background:#e63950;
                            "></td>
                        </tr>

                        <!-- CONTENT -->
                        <tr>
                            <td style="padding:38px 35px;">

                                <h1 style="
                                    margin:0 0 14px;
                                    font-size:25px;
                                    line-height:1.3;
                                    color:#101827;
                                    font-weight:800;
                                ">
                                    {title}
                                </h1>

                                <div style="
                                    font-size:15px;
                                    line-height:1.8;
                                    color:#475569;
                                ">
                                    {body}
                                </div>

                            </td>
                        </tr>

                        <!-- IMPACT SECTION -->
                        <tr>
                            <td style="
                                padding:0 35px 30px;
                            ">

                                <div style="
                                    background:#fff1f2;
                                    border:1px solid #ffe0e4;
                                    border-radius:12px;
                                    padding:18px;
                                    text-align:center;
                                ">

                                    <div style="
                                        font-size:22px;
                                        margin-bottom:7px;
                                    ">
                                        ❤️
                                    </div>

                                    <strong style="
                                        color:#be123c;
                                        font-size:15px;
                                    ">
                                        Be someone's reason to live.
                                    </strong>

                                    <p style="
                                        color:#64748b;
                                        font-size:13px;
                                        margin:7px 0 0;
                                    ">
                                        Together, we can make a life-saving difference.
                                    </p>

                                </div>

                            </td>
                        </tr>

                        <!-- FOOTER -->
                        <tr>
                            <td style="
                                background:#101827;
                                padding:25px 30px;
                                text-align:center;
                            ">

                                <p style="
                                    color:#ffffff;
                                    font-size:14px;
                                    font-weight:bold;
                                    margin:0 0 8px;
                                ">
                                    BloodPixel
                                </p>

                                <p style="
                                    color:#94a3b8;
                                    font-size:12px;
                                    line-height:1.7;
                                    margin:0;
                                ">
                                    A platform built to connect blood donors
                                    with people who need help.
                                </p>

                                <div style="
                                    height:1px;
                                    background:#334155;
                                    margin:18px 0;
                                "></div>

                                <p style="
                                    color:#64748b;
                                    font-size:11px;
                                    margin:0;
                                ">
                                    This is an automated notification from BloodPixel.
                                    Please do not reply to this email.
                                </p>

                            </td>
                        </tr>

                    </table>

                </td>
            </tr>
        </table>

    </body>
    </html>
    """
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

        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")

        correct_username = os.getenv("ADMIN_USERNAME", "").strip()
        correct_password = os.getenv("ADMIN_PASSWORD", "")

        print("Entered username:", repr(username))
        print("Expected username:", repr(correct_username))
        print("Password configured:", bool(correct_password))
        print("Password matches:", password == correct_password)

        if username == correct_username and password == correct_password:
            session["admin_logged_in"] = True
            return redirect(url_for("admin_dashboard"))

        return "Invalid username or password", 401

    return render_template("admin_login.html")
@app.route("/debug-db")
def debug_db():
    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT DATABASE(), @@hostname, CURRENT_USER()"
        )
        connection_info = cursor.fetchone()

        cursor.execute("SHOW COLUMNS FROM blood_requests")
        columns = [row[0] for row in cursor.fetchall()]

        cursor.close()
        conn.close()

        return {
            "database": connection_info[0],
            "hostname": connection_info[1],
            "user": connection_info[2],
            "columns_found": columns,
            "requester_email_exists": "requester_email" in columns,
            "requester_phone_exists": "requester_phone" in columns
        }

    except Exception as e:
        return {"error": str(e)}, 500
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
                is_verified,
                email,
                phone,
                registration_status
            FROM donors
            WHERE registration_status = 'Pending' 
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
                email,
                availability,
                is_verified,
                registration_status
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
                availability,
                email,
                registration_status
            FROM donors
            WHERE registration_status = 'Approved' AND is_verified = 1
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
                status,
                requester_email,
                requester_phone
            FROM blood_requests
            ORDER BY request_id DESC
        """)
        requests_list = cursor.fetchall()
        # Blood Records
        cursor.execute("""
            SELECT
                donor_id,
                full_name,
                blood_group,
                city,
                area,
                blood_report_name,
                verification_status,
                registration_status
            FROM donors
            WHERE blood_report_data IS NOT NULL
            ORDER BY donor_id DESC
        """)

        blood_records = cursor.fetchall()
        # Dashboard statistics
        cursor.execute("SELECT COUNT(*) AS total FROM donors")
        total_donors = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors WHERE registration_status = 'Approved' AND is_verified = 1
        """)
        verified_donors = cursor.fetchone()["total"]

        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM donors WHERE registration_status = 'Pending'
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
            completed_contact_requests=completed_contact_requests,
            blood_records=blood_records,
        )

    except Error as e:
        print("Dashboard database error:", e)
        return "Database error", 500

    finally:
        if conn and conn.is_connected():
            conn.close()

            from flask import Response

@app.route("/admin/donor-report/<int:donor_id>")
def view_donor_report(donor_id):

    if not session.get("admin_logged_in"):
        return redirect(url_for("admin_login"))

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)

        cursor.execute("""
            SELECT blood_report_data, blood_report_name
            FROM donors
            WHERE donor_id = %s
        """, (donor_id,))

        donor = cursor.fetchone()

        if not donor or not donor["blood_report_data"]:
            return "Blood report not found.", 404

        response = Response(
            donor["blood_report_data"],
            mimetype="application/pdf"
        )

        response.headers["Content-Disposition"] = (
            'inline; filename="blood_report.pdf"'
        )
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"

        return response

    except Exception as e:
        print("REPORT VIEW ERROR:", repr(e))
        return "Unable to open blood report.", 500

    finally:
        if cursor:
            cursor.close()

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
    cursor = None
    donor = None
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT full_name, email FROM donors WHERE donor_id = %s", (donor_id,))
        donor = cursor.fetchone()
        if not donor:
            return "Donor not found", 404
        cursor.execute(
            "UPDATE donors SET is_verified = 1, registration_status = 'Approved' WHERE donor_id = %s",
            (donor_id,)
        )
        conn.commit()
    except Error as e:
        print("Donor approval error:", e)
        return "Database error", 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    send_email(
        donor.get("email"),
        "Your BloodPixel donor registration is approved",
        email_layout("Registration approved", f"<p>Hello {donor['full_name']},</p><p>Your BloodPixel donor registration has been approved. Your profile can now appear in donor search when marked available.</p><p>Thank you for helping save lives.</p>")
    )
    return redirect(url_for("admin_dashboard"))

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
    cursor = None
    donor = None
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT full_name, email FROM donors WHERE donor_id = %s AND registration_status = 'Pending'", (donor_id,))
        donor = cursor.fetchone()
        if not donor:
            return "Pending donor not found", 404
        cursor.execute(
            "UPDATE donors SET registration_status = 'Rejected', is_verified = 0 WHERE donor_id = %s",
            (donor_id,)
        )
        conn.commit()
    except Error as e:
        print("Donor rejection error:", e)
        return "Database error", 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    send_email(
        donor.get("email"),
        "Update on your BloodPixel donor registration",
        email_layout("Registration update", f"<p>Hello {donor['full_name']},</p><p>Thank you for registering with BloodPixel. Unfortunately, your donor registration was not approved at this time.</p>")
    )
    return redirect(url_for("admin_dashboard"))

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
        WHERE is_verified = 1 AND registration_status = 'Approved' AND availability = 'Available'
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
    name = request.form.get("name", "").strip()
    blood = request.form.get("blood_group", "").strip()
    city = request.form.get("city", "").strip()
    area = request.form.get("area", "").strip()
    phone = request.form.get("phone", "").strip() or None
    email = request.form.get("email", "").strip().lower()
    consent = request.form.get("consent") == "true"

    report = request.files.get("blood_report")

    valid_groups = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}

    if not name or not city or not valid_email(email) or blood not in valid_groups or not consent:
        return jsonify({
            "error": "Enter your name, valid email, city, blood group, and provide consent."
        }), 400

    if len(name) > 100 or len(city) > 100 or len(area) > 100 or (phone and len(phone) > 20):
        return jsonify({"error": "One or more fields are too long."}), 400

    if not report or not report.filename:
        return jsonify({"error": "Please upload your blood report PDF."}), 400

    if not report.filename.lower().endswith(".pdf"):
        return jsonify({"error": "Only PDF files are allowed."}), 400

    report_data = report.read(5 * 1024 * 1024 + 1)

    if len(report_data) > 5 * 1024 * 1024:
        return jsonify({"error": "PDF must not exceed 5 MB."}), 400

    if not report_data.startswith(b"%PDF-"):
        return jsonify({"error": "Invalid PDF file."}), 400

    report_name = secure_filename(report.filename)[:255] or "blood_report.pdf"

    conn = None
    cursor = None

    try:
        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO donors (
                full_name,
                blood_group,
                city,
                area,
                phone,
                email,
                availability,
                is_verified,
                registration_status,
                blood_report_name,
                blood_report_data,
                verification_status
            )
            VALUES (
                %s, %s, %s, %s, %s, %s,
                'Unavailable', 0, 'Pending',
                %s, %s, 'Pending'
            )
            """,
            (
                name, blood, city, area, phone, email,
                report_name, report_data
            )
        )

        conn.commit()
        donor_id = cursor.lastrowid

    except Exception as e:
        print("DONOR REGISTRATION ERROR:", repr(e))
        return jsonify({
            "error": "Registration could not be saved. Please try again."
        }), 500

    finally:
        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()

    safe_name = escape(name)
    safe_blood = escape(blood)
    safe_city = escape(city)
    safe_email = escape(email)

    admin_email = os.getenv("ADMIN_EMAIL", "").strip()

    admin_html = email_layout(
        "New donor verification required",
        f"""
        <p>A new donor registration with a blood report is waiting for review.</p>
        <ul>
            <li>Name: {safe_name}</li>
            <li>Blood group: {safe_blood}</li>
            <li>City: {safe_city}</li>
            <li>Email: {safe_email}</li>
            <li>Donor ID: {donor_id}</li>
        </ul>
        <p>Log in to the BloodPixel admin dashboard to review the report.</p>
        """
    )

    if admin_email:
        send_email(
            admin_email,
            "BloodPixel: New donor report awaiting verification",
            admin_html
        )

    send_email(
        email,
        "BloodPixel: Registration received",
        email_layout(
            "Registration received",
            f"""
            <p>Hello {safe_name},</p>
            <p>Your registration and blood report have been received successfully.</p>
            <p>Your profile is currently pending administrator verification.</p>
            """
        )
    )

    return jsonify({
        "message": "Registration and blood report submitted successfully. Your profile is pending administrator verification."
    }), 201
@app.post("/api/contact-requests")
def create_contact_request():
    data = request.get_json(silent=True) or {}
    donor_id = data.get("donor_id")
    name = str(data.get("requester_name", "")).strip()
    phone = str(data.get("requester_phone", "")).strip() or None
    email = str(data.get("requester_email", data.get("email", ""))).strip().lower()
    message = str(data.get("message", "")).strip()

    if not name or not valid_email(email) or not donor_id:
        return jsonify({"error": "Please enter your name, a valid email, and select a donor."}), 400
    if len(name) > 100 or (phone and len(phone) > 20):
        return jsonify({"error": "One or more fields are too long."}), 400
    try:
        donor_id = int(donor_id)
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid donor."}), 400

    conn = None
    cursor = None
    donor = None
    try:
        conn = get_db()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""SELECT donor_id, full_name, email FROM donors
            WHERE donor_id = %s AND is_verified = 1
            AND registration_status = 'Approved' AND availability = 'Available'""", (donor_id,))
        donor = cursor.fetchone()
        if not donor:
            return jsonify({"error": "Donor is not available."}), 404
        cursor.execute("""INSERT INTO donor_contact_requests
            (donor_id, requester_name, requester_phone, requester_email, message)
            VALUES (%s, %s, %s, %s, %s)""", (donor_id, name, phone, email, message))
        conn.commit()
        contact_request_id = cursor.lastrowid
    except Error as e:
        print("Contact request error:", e)
        return jsonify({"error": "Could not submit contact request."}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    details = f"<ul><li>Requester: {name}</li><li>Email: {email}</li><li>Phone: {phone or 'Not provided'}</li><li>Donor: {donor['full_name']}</li><li>Message: {message or 'No message'}</li><li>Request ID: {contact_request_id}</li></ul>"
    send_email(os.getenv("ADMIN_EMAIL", ""), "BloodPixel: New donor contact request", email_layout("New contact request", details))
    if donor.get("email"):
        send_email(donor["email"], "Someone wants to contact you through BloodPixel", email_layout("New contact request", f"<p>Hello {donor['full_name']},</p><p>Someone has requested to contact you as a donor.</p>{details}"))
    send_email(email, "Your BloodPixel contact request was received", email_layout("Contact request received", f"<p>Hello {name},</p><p>Your contact request has been submitted successfully.</p>"))
    return jsonify({"message": "Contact request submitted successfully."}), 201

@app.post("/api/requests")
def create_blood_request():
    data = request.get_json(silent=True) or {}
    name = str(data.get("patient_name", "")).strip()
    blood = str(data.get("blood_group", "")).strip()
    city = str(data.get("city", "")).strip()
    hospital = str(data.get("hospital_name", "")).strip()
    email = str(data.get("requester_email", data.get("email", ""))).strip().lower()
    phone = str(data.get("requester_phone", data.get("phone", ""))).strip() or None
    units = data.get("units")
    urgency = str(data.get("urgency", "Urgent")).strip()
    valid_groups = {"A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"}
    try:
        units = int(units)
    except (TypeError, ValueError):
        units = 0
    if not name or not city or not hospital or not valid_email(email) or blood not in valid_groups or not 1 <= units <= 20:
        return jsonify({"error": "Enter all required details, including a valid email, and check the values."}), 400
    if len(name) > 100 or len(city) > 100 or len(hospital) > 150 or (phone and len(phone) > 20):
        return jsonify({"error": "One or more fields are too long."}), 400
    if urgency not in {"Urgent", "Within 24 hours", "Planned"}:
        urgency = "Urgent"

    conn = None
    cursor = None
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""INSERT INTO blood_requests
            (patient_name, blood_group, city, hospital_name, units, urgency, status, requester_email, requester_phone)
            VALUES (%s, %s, %s, %s, %s, %s, 'Pending', %s, %s)""",
            (name, blood, city, hospital, units, urgency, email, phone))
        conn.commit()
        request_id = cursor.lastrowid
    except Exception as e:
        print("EMERGENCY REQUEST ERROR TYPE:", type(e).__name__)
        print("EMERGENCY REQUEST FULL ERROR:", repr(e))
        return jsonify({"error": str(e)}), 500
    finally:
        if cursor:
            cursor.close()
        if conn and conn.is_connected():
            conn.close()

    details = f"<ul><li>Patient/contact name: {name}</li><li>Blood group: {blood}</li><li>City: {city}</li><li>Hospital: {hospital}</li><li>Units: {units}</li><li>Urgency: {urgency}</li><li>Email: {email}</li><li>Phone: {phone or 'Not provided'}</li><li>Request ID: {request_id}</li></ul>"
    send_email(os.getenv("ADMIN_EMAIL", ""), "BloodPixel: New emergency blood request", email_layout("New emergency request", details))
    send_email(email, "Your BloodPixel emergency request was received", email_layout("Request received", f"<p>Hello {name},</p><p>Your blood request has been received. For urgent needs, contact a licensed blood bank or hospital directly.</p>{details}"))

    # Notify approved, available donors matching blood group and city.
    match_conn = None
    match_cursor = None
    try:
        match_conn = get_db()
        match_cursor = match_conn.cursor(dictionary=True)
        match_cursor.execute("""SELECT full_name, email FROM donors
            WHERE blood_group = %s AND LOWER(city) = LOWER(%s)
            AND is_verified = 1 AND registration_status = 'Approved'
            AND availability = 'Available' AND email IS NOT NULL AND email <> ''""", (blood, city))
        matches = match_cursor.fetchall()
        for match in matches:
            send_email(match["email"], f"BloodPixel: {blood} blood needed in {city}",
                email_layout("A matching blood request needs attention", f"<p>Hello {match['full_name']},</p><p>A blood request matching your blood group has been submitted in your city.</p><ul><li>Blood group: {blood}</li><li>City: {city}</li><li>Hospital: {hospital}</li><li>Units: {units}</li><li>Urgency: {urgency}</li></ul><p>If you are willing and medically eligible to donate, please contact the hospital directly using its official contact details.</p>"))
    except Error as e:
        print("Matching donor notification lookup error:", e)
    finally:
        if match_cursor:
            match_cursor.close()
        if match_conn and match_conn.is_connected():
            match_conn.close()

    return jsonify({"message": "Request saved. Please contact the hospital or a licensed blood bank directly for urgent needs."}), 201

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
                cr.requester_email,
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
