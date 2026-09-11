from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
from db import get_db_connection

app = Flask(__name__)
app.secret_key = 'viva_scheduler_secret_key_demo'

# Login required decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Role authorization decorator
def role_required(*roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if 'role' not in session or session['role'] not in roles:
                flash('Access denied. Authorized personnel only.', 'danger')
                return redirect(url_for('index'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

@app.route('/')
def index():
    return redirect(url_for('schedule'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        student_name = request.form.get('student_name', '').strip()
        register_number = request.form.get('register_number', '').strip()
        project_title = request.form.get('project_title', '').strip()
        guide_name = request.form.get('guide_name', '').strip()
        password = request.form.get('password', '').strip()

        if not (student_name and register_number and project_title and guide_name and password):
            flash('All fields are required for student registration.', 'danger')
            return render_template('register.html')

        hashed_pw = generate_password_hash(password)
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            # Insert user record
            cursor.execute(
                "INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                (register_number, hashed_pw, 'student')
            )
            user_id = cursor.lastrowid

            # Insert student record
            cursor.execute(
                "INSERT INTO students (user_id, student_name, register_number, project_title, guide_name) VALUES (%s, %s, %s, %s, %s)",
                (user_id, student_name, register_number, project_title, guide_name)
            )
            conn.commit()
            flash('Registration successful! Please log in.', 'success')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Registration failed. Register number may already exist.', 'danger')
        finally:
            cursor.close()
            conn.close()

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        user = cursor.fetchone()

        if user:
            # Check password hash or simple match for demo seed
            stored_pw = user['password']
            pw_match = check_password_hash(stored_pw, password) or (stored_pw == password)
            if pw_match:
                session['user_id'] = user['id']
                session['username'] = user['username']
                session['role'] = user['role']
                flash(f'Welcome, {user["username"]}!', 'success')

                if user['role'] == 'student':
                    return redirect(url_for('student_dashboard'))
                elif user['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                elif user['role'] == 'guide':
                    return redirect(url_for('guide_dashboard'))

        flash('Invalid username or password.', 'danger')
        cursor.close()
        conn.close()

    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))

@app.route('/student/dashboard', methods=['GET', 'POST'])
@login_required
@role_required('student')
def student_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Fetch student details
    cursor.execute("SELECT * FROM students WHERE user_id = %s", (session['user_id'],))
    student = cursor.fetchone()

    if request.method == 'POST' and student:
        preferred_date = request.form.get('preferred_date', '').strip()
        if preferred_date:
            cursor.execute("UPDATE students SET preferred_date = %s WHERE id = %s", (preferred_date, student['id']))
            conn.commit()
            flash('Preferred viva date updated successfully.', 'success')
            return redirect(url_for('student_dashboard'))

    # Fetch assigned slot details if available
    schedule = None
    evaluation = None
    if student:
        cursor.execute("SELECT * FROM schedules WHERE student_id = %s", (student['id'],))
        schedule = cursor.fetchone()
        cursor.execute("SELECT * FROM evaluations WHERE student_id = %s", (student['id'],))
        evaluation = cursor.fetchone()

    cursor.close()
    conn.close()
    return render_template('student_dashboard.html', student=student, schedule=schedule, evaluation=evaluation)

@app.route('/admin/dashboard', methods=['GET', 'POST'])
@login_required
@role_required('admin')
def admin_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        viva_date = request.form.get('viva_date')
        time_slot = request.form.get('time_slot')
        panel_members = request.form.get('panel_members')

        if student_id and viva_date and time_slot and panel_members:
            cursor.execute("SELECT * FROM schedules WHERE student_id = %s", (student_id,))
            existing = cursor.fetchone()

            if existing:
                cursor.execute(
                    "UPDATE schedules SET viva_date = %s, time_slot = %s, panel_members = %s, status = 'Scheduled' WHERE student_id = %s",
                    (viva_date, time_slot, panel_members, student_id)
                )
            else:
                cursor.execute(
                    "INSERT INTO schedules (student_id, viva_date, time_slot, panel_members, status) VALUES (%s, %s, %s, %s, 'Scheduled')",
                    (student_id, viva_date, time_slot, panel_members)
                )
            conn.commit()
            flash('Viva slot assigned successfully!', 'success')
            return redirect(url_for('admin_dashboard'))

    # Fetch all students with their schedules and evaluations
    cursor.execute("""
        SELECT s.*,
               sc.viva_date, sc.time_slot, sc.panel_members, sc.status AS schedule_status,
               e.marks, e.remarks
        FROM students s
        LEFT JOIN schedules sc ON s.id = sc.student_id
        LEFT JOIN evaluations e ON s.id = e.student_id
        ORDER BY s.id ASC
    """)
    students = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('admin_dashboard.html', students=students)

@app.route('/guide/dashboard', methods=['GET', 'POST'])
@login_required
@role_required('guide')
def guide_dashboard():
    conn = get_db_connection()
    cursor = conn.cursor()

    if request.method == 'POST':
        student_id = request.form.get('student_id')
        marks = request.form.get('marks')
        remarks = request.form.get('remarks')
        mark_completed = request.form.get('mark_completed')

        if student_id:
            # Update or insert evaluation
            cursor.execute("SELECT * FROM evaluations WHERE student_id = %s", (student_id,))
            existing_eval = cursor.fetchone()

            if existing_eval:
                cursor.execute(
                    "UPDATE evaluations SET marks = %s, remarks = %s WHERE student_id = %s",
                    (marks, remarks, student_id)
                )
            else:
                cursor.execute(
                    "INSERT INTO evaluations (student_id, marks, remarks) VALUES (%s, %s, %s)",
                    (student_id, marks, remarks)
                )

            # Option to update schedule status to Completed
            if mark_completed == '1':
                cursor.execute(
                    "UPDATE schedules SET status = 'Completed' WHERE student_id = %s",
                    (student_id,)
                )

            conn.commit()
            flash('Evaluation and remarks submitted successfully.', 'success')
            return redirect(url_for('guide_dashboard'))

    # Fetch students for guide view
    cursor.execute("""
        SELECT s.*,
               sc.viva_date, sc.time_slot, sc.panel_members, sc.status AS schedule_status,
               e.marks, e.remarks
        FROM students s
        LEFT JOIN schedules sc ON s.id = sc.student_id
        LEFT JOIN evaluations e ON s.id = e.student_id
        ORDER BY s.id ASC
    """)
    students = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('guide_dashboard.html', students=students)

@app.route('/schedule')
def schedule():
    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT s.student_name, s.register_number, s.project_title, s.guide_name,
               sc.viva_date, sc.time_slot, sc.panel_members,
               COALESCE(sc.status, 'Pending Slot Request') AS status
        FROM students s
        LEFT JOIN schedules sc ON s.id = sc.student_id
        ORDER BY sc.viva_date ASC, sc.time_slot ASC
    """)
    schedules = cursor.fetchall()

    cursor.close()
    conn.close()
    return render_template('schedule.html', schedules=schedules)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
