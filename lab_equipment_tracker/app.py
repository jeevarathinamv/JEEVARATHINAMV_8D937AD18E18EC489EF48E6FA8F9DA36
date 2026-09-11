from flask import Flask, render_template, request, redirect, url_for, flash, session
from functools import wraps
from datetime import datetime
import db

app = Flask(__name__)
app.secret_key = 'lab_equipment_repair_tracker_secret_key'

# Initialize database tables on startup
db.init_db()

# Login decorator
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# Admin decorator
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('role') != 'admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

@app.context_processor
def inject_year():
    return {'year': datetime.now().year}

@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            flash(f"Welcome back, {user['full_name']}!", 'success')

            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('register.html')

        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE username = %s", (username,))
        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            flash('Username already taken. Please choose another.', 'danger')
            return render_template('register.html')

        cursor.execute("""
            INSERT INTO users (username, password, full_name, role)
            VALUES (%s, %s, %s, %s)
        """, (username, password, full_name, 'staff'))
        conn.commit()
        conn.close()

        flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    user_id = session['user_id']
    role = session['role']

    if role == 'admin':
        return redirect(url_for('admin_dashboard'))

    conn = db.get_db_connection()
    cursor = conn.cursor()

    # Staff metrics & recent complaints
    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE user_id = %s", (user_id,))
    total_complaints = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE user_id = %s AND status = 'Pending'", (user_id,))
    pending_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE user_id = %s AND status = 'In Repair'", (user_id,))
    in_repair_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE user_id = %s AND status = 'Repaired'", (user_id,))
    repaired_count = cursor.fetchone()['total']

    cursor.execute("SELECT * FROM complaints WHERE user_id = %s ORDER BY id DESC LIMIT 5", (user_id,))
    recent_complaints = cursor.fetchall()

    conn.close()

    return render_template('dashboard.html',
                           total=total_complaints,
                           pending=pending_count,
                           in_repair=in_repair_count,
                           repaired=repaired_count,
                           recent_complaints=recent_complaints)

@app.route('/report', methods=['GET', 'POST'])
@login_required
def report_problem():
    if request.method == 'POST':
        equipment_name = request.form.get('equipment_name', '').strip()
        lab_name = request.form.get('lab_name', '').strip()
        equipment_id = request.form.get('equipment_id', '').strip()
        problem_desc = request.form.get('problem_desc', '').strip()
        date_reported = request.form.get('date_reported', '').strip()

        if not (equipment_name and lab_name and equipment_id and problem_desc and date_reported):
            flash('Please fill in all required fields.', 'danger')
            return render_template('report_problem.html', today=datetime.now().strftime('%Y-%m-%d'))

        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO complaints (user_id, equipment_name, lab_name, equipment_id, problem_desc, date_reported, status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, (session['user_id'], equipment_name, lab_name, equipment_id, problem_desc, date_reported, 'Pending'))
        conn.commit()
        conn.close()

        flash('Equipment problem reported successfully!', 'success')
        return redirect(url_for('view_complaints'))

    today = datetime.now().strftime('%Y-%m-%d')
    return render_template('report_problem.html', today=today)

@app.route('/complaints')
@login_required
def view_complaints():
    user_id = session['user_id']
    search_query = request.args.get('search', '').strip()
    status_filter = request.args.get('status', 'All').strip()

    conn = db.get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM complaints WHERE user_id = %s"
    params = [user_id]

    if search_query:
        query += " AND (equipment_name LIKE %s OR equipment_id LIKE %s OR lab_name LIKE %s)"
        like_str = f"%{search_query}%"
        params.extend([like_str, like_str, like_str])

    if status_filter and status_filter != 'All':
        query += " AND status = %s"
        params.append(status_filter)

    query += " ORDER BY id DESC"

    cursor.execute(query, tuple(params))
    complaints = cursor.fetchall()
    conn.close()

    return render_template('view_complaints.html',
                           complaints=complaints,
                           search_query=search_query,
                           status_filter=status_filter)

@app.route('/admin')
@app.route('/admin/dashboard')
@login_required
@admin_required
def admin_dashboard():
    search_query = request.args.get('search', '').strip()
    status_filter = request.args.get('status', 'All').strip()

    conn = db.get_db_connection()
    cursor = conn.cursor()

    # Admin Summary Metrics
    cursor.execute("SELECT COUNT(*) as total FROM complaints")
    total_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE status = 'Pending'")
    pending_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE status = 'In Repair'")
    in_repair_count = cursor.fetchone()['total']

    cursor.execute("SELECT COUNT(*) as total FROM complaints WHERE status = 'Repaired'")
    repaired_count = cursor.fetchone()['total']

    # Fetch Complaints list with Reporter Name
    query = """
        SELECT c.*, u.full_name as reported_by
        FROM complaints c
        JOIN users u ON c.user_id = u.id
        WHERE 1=1
    """
    params = []

    if search_query:
        query += " AND (c.equipment_name LIKE %s OR c.equipment_id LIKE %s OR c.lab_name LIKE %s OR u.full_name LIKE %s)"
        like_str = f"%{search_query}%"
        params.extend([like_str, like_str, like_str, like_str])

    if status_filter and status_filter != 'All':
        query += " AND c.status = %s"
        params.append(status_filter)

    query += " ORDER BY c.id DESC"

    cursor.execute(query, tuple(params))
    complaints = cursor.fetchall()
    conn.close()

    return render_template('admin_dashboard.html',
                           complaints=complaints,
                           total=total_count,
                           pending=pending_count,
                           in_repair=in_repair_count,
                           repaired=repaired_count,
                           search_query=search_query,
                           status_filter=status_filter)

@app.route('/admin/update_status/<int:complaint_id>', methods=['POST'])
@login_required
@admin_required
def update_status(complaint_id):
    new_status = request.form.get('status', '').strip()
    if new_status in ['Pending', 'In Repair', 'Repaired']:
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE complaints SET status = %s WHERE id = %s", (new_status, complaint_id))
        conn.commit()
        conn.close()
        flash('Complaint repair status updated successfully.', 'success')
    else:
        flash('Invalid status selected.', 'danger')

    return redirect(url_for('admin_dashboard'))

@app.route('/admin/delete/<int:complaint_id>', methods=['POST'])
@login_required
@admin_required
def delete_complaint(complaint_id):
    conn = db.get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM complaints WHERE id = %s", (complaint_id,))
    conn.commit()
    conn.close()

    flash('Complaint record deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
