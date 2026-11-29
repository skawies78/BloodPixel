# BloodPixel Full-Stack Starter (HTML + CSS + JavaScript + Flask + MySQL)

This is a local development MVP starter. It includes:
- Responsive BloodPixel frontend
- Donor registration endpoint
- Donor search by blood group and city
- Emergency blood request endpoint
- MySQL schema and a fictional verified demo donor listing
- Parameterized SQL queries and basic input validation

## 1. Install prerequisites
Install Python 3.10+ and MySQL Server. VS Code is recommended.

## 2. Create the database
Open MySQL Workbench or the MySQL command line and run the contents of `schema.sql`.

## 3. Set up Python
Open a terminal in this project folder:

Windows:
```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 4. Configure MySQL credentials
Set environment variables before starting the app.

Windows PowerShell:
```powershell
$env:DB_HOST="localhost"
$env:DB_USER="root"
$env:DB_PASSWORD="YOUR_MYSQL_PASSWORD"
$env:DB_NAME="bloodpixel_db"
```

macOS/Linux:
```bash
export DB_HOST=localhost
export DB_USER=root
export DB_PASSWORD='YOUR_MYSQL_PASSWORD'
export DB_NAME=bloodpixel_db
```

## 5. Run
```bash
python app.py
```
Open http://127.0.0.1:5000 in your browser.

## 6. Verify a new donor (development only)
New registrations are inserted with `is_verified = 0`, so they do not appear in public search until reviewed. To verify a test donor in MySQL Workbench, inspect the record and then run an explicit update, for example:
```sql
UPDATE donors SET is_verified = 1 WHERE donor_id = 2;
```
Use the correct donor_id from your own database. Do not automate verification in a real service.

## Important safety and deployment notes
- The included demo donor is fictional. Never use it to contact anyone.
- Do not publish this development server to the internet as-is.
- This starter does not yet include user accounts, admin authentication, hospital inventory management, SMS/email notifications, audit trails, or production-grade security.
- Before real deployment, add HTTPS, secure authentication and role-based access, CSRF protection, rate limiting, server-side secrets management, consent and privacy workflows, audit logs, backups, and compliance review under applicable Indian laws and blood-bank rules.
- Do not expose donor phone numbers in public search. This starter intentionally omits them from search responses.
- Donor eligibility, actual stock, compatibility testing and transfusion decisions must be handled by licensed blood banks and qualified healthcare professionals. For an emergency, contact a hospital or licensed blood bank directly.
