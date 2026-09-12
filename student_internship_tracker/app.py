import os
import functools
import datetime
from flask import Flask, render_template, request, redirect, url_for, flash, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from db import get_db, init_db

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'student_internship_secret_key_123')

# Upload configuration
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ALLOWED_EXTENSIONS = {'pdf', 'doc', 'docx', 'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16 MB max limit

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Ensure database is initialized
init_db()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def login_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @functools.wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in as Admin.', 'warning')
            return redirect(url_for('login'))
        if session.get('role') != 'admin':
            flash('Access denied. Admin rights required.', 'danger')
            return redirect(url_for('student_dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# --- AUTHENTICATION ROUTES ---

@app.route('/')
def index():
    if 'user_id' in session:
        if session.get('role') == 'admin':
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('student_dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        register_number = request.form.get('register_number', '').strip()
        department = request.form.get('department', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')

        if not name or not register_number or not department or not email or not password:
            flash('All fields are required.', 'danger')
            return render_template('register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        db = get_db()
        cursor = db.cursor()

        cursor.execute("SELECT id FROM users WHERE email = %s OR register_number = %s", (email, register_number))
        existing = cursor.fetchone()
        if existing:
            flash('Email or Register Number already registered.', 'danger')
            db.close()
            return render_template('register.html')

        hashed_password = generate_password_hash(password)
        cursor.execute(
            "INSERT INTO users (name, register_number, department, email, password, role) VALUES (%s, %s, %s, %s, %s, %s)",
            (name, register_number, department, email, hashed_password, 'student')
        )
        db.commit()
        db.close()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user_id' in session:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email_or_reg = request.form.get('email_or_reg', '').strip()
        password = request.form.get('password', '')

        if not email_or_reg or not password:
            flash('Please fill in all fields.', 'danger')
            return render_template('login.html')

        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email = %s OR register_number = %s",
            (email_or_reg.lower(), email_or_reg)
        )
        user = cursor.fetchone()
        db.close()

        if user:
            if check_password_hash(user['password'], password) or user['password'] == password:
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['email'] = user['email']
                session['role'] = user['role']
                session['register_number'] = user.get('register_number', '')

                flash(f"Welcome back, {user['name']}!", 'success')
                if user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('student_dashboard'))

        flash('Invalid credentials. Please try again.', 'danger')

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('login'))

# --- STUDENT ROUTES ---

@app.route('/student/dashboard')
@login_required
def student_dashboard():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))

    student_id = session['user_id']
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM users WHERE id = %s", (student_id,))
    student_info = cursor.fetchone()

    cursor.execute(
        "SELECT * FROM internship_applications WHERE student_id = %s ORDER BY created_at DESC",
        (student_id,)
    )
    applications = cursor.fetchall()

    for app_item in applications:
        cursor.execute(
            "SELECT * FROM documents WHERE application_id = %s ORDER BY id ASC",
            (app_item['id'],)
        )
        app_item['documents'] = cursor.fetchall()

    db.close()
    return render_template('student_dashboard.html', student=student_info, applications=applications)

@app.route('/student/apply', methods=['GET', 'POST'])
@login_required
def apply_internship():
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        company_name = request.form.get('company_name', '').strip()
        internship_role = request.form.get('internship_role', '').strip()
        start_date = request.form.get('start_date', '').strip()
        end_date = request.form.get('end_date', '').strip()
        application_date = request.form.get('application_date', '').strip() or str(datetime.date.today())

        if not company_name or not internship_role or not start_date or not end_date:
            flash('Please complete all application details.', 'danger')
            return render_template('apply.html', today=str(datetime.date.today()))

        student_id = session['user_id']
        db = get_db()
        cursor = db.cursor()

        cursor.execute(
            "INSERT INTO internship_applications (student_id, company_name, internship_role, start_date, end_date, application_date, status) VALUES (%s, %s, %s, %s, %s, %s, %s)",
            (student_id, company_name, internship_role, start_date, end_date, application_date, 'Pending')
        )
        app_id = cursor.lastrowid
        db.commit()
        db.close()

        flash('Internship Application created successfully! Now please upload your required documents.', 'success')
        return redirect(url_for('upload_documents', application_id=app_id))

    return render_template('apply.html', today=str(datetime.date.today()))

@app.route('/student/upload/<int:application_id>', methods=['GET', 'POST'])
@login_required
def upload_documents(application_id):
    if session.get('role') == 'admin':
        return redirect(url_for('admin_dashboard'))

    student_id = session['user_id']
    db = get_db()
    cursor = db.cursor()

    cursor.execute("SELECT * FROM internship_applications WHERE id = %s AND student_id = %s", (application_id, student_id))
    app_data = cursor.fetchone()

    if not app_data:
        db.close()
        flash('Application not found or access unauthorized.', 'danger')
        return redirect(url_for('student_dashboard'))

    REQUIRED_DOCS = [
        'Resume',
        'College ID',
        'Offer Letter',
        'Internship Certificate',
        'Other Required Document'
    ]

    if request.method == 'POST':
        uploaded_count = 0
        for doc_type in REQUIRED_DOCS:
            form_key = doc_type.lower().replace(' ', '_')
            file = request.files.get(form_key)

            if file and file.filename != '':
                if allowed_file(file.filename):
                    filename = secure_filename(f"app_{application_id}_{form_key}_{file.filename}")
                    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                    file.save(save_path)

                    cursor.execute(
                        "SELECT id FROM documents WHERE application_id = %s AND document_type = %s",
                        (application_id, doc_type)
                    )
                    existing_doc = cursor.fetchone()

                    if existing_doc:
                        cursor.execute(
                            "UPDATE documents SET file_path = %s, original_filename = %s, status = %s, remarks = NULL WHERE id = %s",
                            (filename, file.filename, 'Pending', existing_doc['id'])
                        )
                    else:
                        cursor.execute(
                            "INSERT INTO documents (application_id, document_type, file_path, original_filename, status) VALUES (%s, %s, %s, %s, %s)",
                            (application_id, doc_type, filename, file.filename, 'Pending')
                        )
                    uploaded_count += 1
                else:
                    flash(f"Invalid file format for {doc_type}. Allowed formats: PDF, DOC, DOCX, PNG, JPG.", 'warning')

        db.commit()

        if uploaded_count > 0:
            flash(f"Successfully uploaded {uploaded_count} document(s).", 'success')
        else:
            flash('No files were selected for upload.', 'info')

        db.close()
        return redirect(url_for('upload_documents', application_id=application_id))

    cursor.execute("SELECT * FROM documents WHERE application_id = %s", (application_id,))
    uploaded_docs = cursor.fetchall()
    uploaded_dict = {d['document_type']: d for d in uploaded_docs}

    db.close()
    return render_template('upload_documents.html', app_data=app_data, required_docs=REQUIRED_DOCS, uploaded_dict=uploaded_dict)

@app.route('/uploads/<filename>')
@login_required
def view_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# --- ADMIN ROUTES ---

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    filter_status = request.args.get('status', 'All')
    db = get_db()
    cursor = db.cursor()

    if filter_status and filter_status in ['Pending', 'Approved', 'Rejected']:
        cursor.execute("""
            SELECT a.*, u.name as student_name, u.register_number, u.department, u.email
            FROM internship_applications a
            JOIN users u ON a.student_id = u.id
            WHERE a.status = %s
            ORDER BY a.created_at DESC
        """, (filter_status,))
    else:
        cursor.execute("""
            SELECT a.*, u.name as student_name, u.register_number, u.department, u.email
            FROM internship_applications a
            JOIN users u ON a.student_id = u.id
            ORDER BY a.created_at DESC
        """)
    applications = cursor.fetchall()

    for app_item in applications:
        cursor.execute("SELECT * FROM documents WHERE application_id = %s", (app_item['id'],))
        app_item['documents'] = cursor.fetchall()

    # Metrics overview
    cursor.execute("SELECT COUNT(*) as count FROM internship_applications")
    total_apps = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM internship_applications WHERE status = 'Pending'")
    pending_apps = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM internship_applications WHERE status = 'Approved'")
    approved_apps = cursor.fetchone()['count']
    cursor.execute("SELECT COUNT(*) as count FROM internship_applications WHERE status = 'Rejected'")
    rejected_apps = cursor.fetchone()['count']

    db.close()
    return render_template(
        'admin_dashboard.html',
        applications=applications,
        filter_status=filter_status,
        metrics={
            'total': total_apps,
            'pending': pending_apps,
            'approved': approved_apps,
            'rejected': rejected_apps
        }
    )

@app.route('/admin/application/<int:application_id>')
@admin_required
def admin_view_application(application_id):
    db = get_db()
    cursor = db.cursor()

    cursor.execute("""
        SELECT a.*, u.name as student_name, u.register_number, u.department, u.email
        FROM internship_applications a
        JOIN users u ON a.student_id = u.id
        WHERE a.id = %s
    """, (application_id,))
    app_data = cursor.fetchone()

    if not app_data:
        db.close()
        flash('Application not found.', 'danger')
        return redirect(url_for('admin_dashboard'))

    cursor.execute("SELECT * FROM documents WHERE application_id = %s ORDER BY id ASC", (application_id,))
    documents = cursor.fetchall()

    db.close()
    return render_template('admin_view_application.html', app_data=app_data, documents=documents)

@app.route('/admin/document/<int:doc_id>/verify', methods=['POST'])
@admin_required
def verify_document(doc_id):
    status = request.form.get('status', 'Verified')
    remarks = request.form.get('remarks', '').strip()
    application_id = request.form.get('application_id')

    if status not in ['Verified', 'Rejected', 'Pending']:
        status = 'Verified'

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE documents SET status = %s, remarks = %s WHERE id = %s",
        (status, remarks, doc_id)
    )
    db.commit()
    db.close()

    flash(f'Document status updated to {status}.', 'success')
    return redirect(url_for('admin_view_application', application_id=application_id))

@app.route('/admin/application/<int:application_id>/status', methods=['POST'])
@admin_required
def update_application_status(application_id):
    status = request.form.get('status', 'Pending')

    if status not in ['Pending', 'Approved', 'Rejected']:
        status = 'Pending'

    db = get_db()
    cursor = db.cursor()

    cursor.execute(
        "UPDATE internship_applications SET status = %s WHERE id = %s",
        (status, application_id)
    )
    db.commit()
    db.close()

    flash(f'Overall application status updated to {status}.', 'success')
    return redirect(url_for('admin_view_application', application_id=application_id))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
