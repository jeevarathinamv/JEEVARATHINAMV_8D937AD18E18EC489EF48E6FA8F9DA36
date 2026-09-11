from flask import Flask, render_template, request, redirect, url_for, flash, session
from db import get_db_connection
import os
import uuid
import qrcode
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'super_secret_college_certificate_key'

# Directory for QR code images
QR_FOLDER = os.path.join(app.root_path, 'static', 'qrcodes')
os.makedirs(QR_FOLDER, exist_ok=True)

@app.context_processor
def inject_now():
    return {'year': datetime.now().year}

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '').strip()

        db = get_db_connection()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE register_no = %s OR email = %s", (identifier, identifier))
        user = cursor.fetchone()
        cursor.close()

        if user and user['password'] == password:
            session['user_id'] = user['id']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            session['register_no'] = user['register_no']
            flash(f"Welcome back, {user['full_name']}!", "success")

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash("Invalid credentials! Please check your ID/Email and password.", "danger")

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        register_no = request.form.get('register_no', '').strip()
        department = request.form.get('department', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        db = get_db_connection()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM users WHERE register_no = %s OR email = %s", (register_no, email))
        existing_user = cursor.fetchone()

        if existing_user:
            flash("Student with this Register Number or Email already exists!", "danger")
            cursor.close()
        else:
            cursor.execute(
                "INSERT INTO users (full_name, email, register_no, department, password, role) VALUES (%s, %s, %s, %s, %s, %s)",
                (full_name, email, register_no, department, password, 'student')
            )
            cursor.close()
            flash("Registration successful! You can now log in.", "success")
            return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/student/dashboard')
def student_dashboard():
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Please log in as a student to access the dashboard.", "warning")
        return redirect(url_for('login'))

    user_id = session['user_id']
    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    student = cursor.fetchone()

    cursor.execute("""
        SELECT * FROM certificate_requests
        WHERE user_id = %s
        ORDER BY id DESC
    """, (user_id,))
    requests = cursor.fetchall()
    cursor.close()

    return render_template('student_dashboard.html', student=student, requests=requests)

@app.route('/student/request-certificate', methods=['GET', 'POST'])
def request_certificate():
    if 'user_id' not in session or session.get('role') != 'student':
        flash("Please log in as a student to request a certificate.", "warning")
        return redirect(url_for('login'))

    if request.method == 'POST':
        certificate_type = request.form.get('certificate_type', '').strip()
        purpose = request.form.get('purpose', '').strip()

        if not certificate_type or not purpose:
            flash("Please fill in all required fields.", "danger")
        else:
            user_id = session['user_id']
            db = get_db_connection()
            cursor = db.cursor()
            cursor.execute(
                "INSERT INTO certificate_requests (user_id, certificate_type, purpose, status) VALUES (%s, %s, %s, %s)",
                (user_id, certificate_type, purpose, 'Pending')
            )
            cursor.close()
            flash("Certificate request submitted successfully!", "success")
            return redirect(url_for('student_dashboard'))

    return render_template('request_certificate.html')

@app.route('/admin/dashboard')
def admin_dashboard():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Admin access required.", "danger")
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor()

    cursor.execute("""
        SELECT cr.*, u.full_name, u.register_no, u.department, u.email
        FROM certificate_requests cr
        JOIN users u ON cr.user_id = u.id
        ORDER BY cr.id DESC
    """)
    requests = cursor.fetchall()

    stats = {
        'pending': sum(1 for r in requests if r['status'] == 'Pending'),
        'approved': sum(1 for r in requests if r['status'] == 'Approved'),
        'rejected': sum(1 for r in requests if r['status'] == 'Rejected')
    }

    cursor.close()
    return render_template('admin_dashboard.html', requests=requests, stats=stats)

@app.route('/admin/approve/<int:req_id>')
def approve_request(req_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Admin access required.", "danger")
        return redirect(url_for('login'))

    # Generate Unique Certificate ID
    certificate_id = f"CERT-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:6].upper()}"
    processed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    # Verification URL that QR Code points to
    verification_url = url_for('verify_certificate', certificate_id=certificate_id, _external=True)

    # Generate QR Code image
    qr_img = qrcode.make(verification_url)
    qr_filename = f"{certificate_id}.png"
    qr_filepath = os.path.join(QR_FOLDER, qr_filename)
    qr_img.save(qr_filepath)

    relative_qr_path = f"qrcodes/{qr_filename}"

    # Update Database
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        UPDATE certificate_requests
        SET certificate_id = %s, status = 'Approved', qr_code_path = %s, processed_at = %s
        WHERE id = %s
    """, (certificate_id, relative_qr_path, processed_at, req_id))
    cursor.close()

    flash(f"Certificate approved! Generated Certificate ID: {certificate_id}", "success")
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:req_id>', methods=['POST'])
def reject_request(req_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        flash("Admin access required.", "danger")
        return redirect(url_for('login'))

    rejection_reason = request.form.get('rejection_reason', 'Not specified').strip()
    processed_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        UPDATE certificate_requests
        SET status = 'Rejected', rejection_reason = %s, processed_at = %s
        WHERE id = %s
    """, (rejection_reason, processed_at, req_id))
    cursor.close()

    flash("Certificate request has been rejected.", "info")
    return redirect(url_for('admin_dashboard'))

@app.route('/certificate/view/<int:req_id>')
def view_certificate(req_id):
    if 'user_id' not in session:
        flash("Please log in to view certificates.", "warning")
        return redirect(url_for('login'))

    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        SELECT cr.*, u.full_name, u.register_no, u.department, u.email
        FROM certificate_requests cr
        JOIN users u ON cr.user_id = u.id
        WHERE cr.id = %s
    """, (req_id,))
    req = cursor.fetchone()
    cursor.close()

    if not req or req['status'] != 'Approved':
        flash("Certificate not found or not yet approved.", "danger")
        return redirect(url_for('student_dashboard'))

    # Security check: Students can only view their own certificate
    if session.get('role') == 'student' and req['user_id'] != session['user_id']:
        flash("Unauthorized access.", "danger")
        return redirect(url_for('student_dashboard'))

    return render_template('view_certificate.html', request_data=req)

@app.route('/verify/<certificate_id>')
def verify_certificate(certificate_id):
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("""
        SELECT cr.*, u.full_name, u.register_no, u.department, u.email
        FROM certificate_requests cr
        JOIN users u ON cr.user_id = u.id
        WHERE cr.certificate_id = %s AND cr.status = 'Approved'
    """, (certificate_id,))
    cert = cursor.fetchone()
    cursor.close()

    return render_template('verify.html', cert=cert)

@app.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
