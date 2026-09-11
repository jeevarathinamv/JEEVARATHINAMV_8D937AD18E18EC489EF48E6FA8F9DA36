import os
import sqlite3
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session

try:
    import pymysql
    PYMYSQL_AVAILABLE = True
except ImportError:
    PYMYSQL_AVAILABLE = False

app = Flask(__name__)
app.secret_key = 'college_parcel_secret_key_2025'

# Database Configuration
DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASS = os.environ.get('DB_PASS', '')
DB_NAME = os.environ.get('DB_NAME', 'parcel_db')

SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), 'college_parcel.db')


class Database:
    @staticmethod
    def get_connection():
        if PYMYSQL_AVAILABLE:
            try:
                conn = pymysql.connect(
                    host=DB_HOST,
                    user=DB_USER,
                    password=DB_PASS,
                    database=DB_NAME,
                    cursorclass=pymysql.cursors.DictCursor,
                    autocommit=True
                )
                return conn, 'mysql'
            except Exception:
                pass

        # Fallback to SQLite
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn, 'sqlite'

    @classmethod
    def init_db(cls):
        conn, db_type = cls.get_connection()
        if db_type == 'sqlite':
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    reg_no TEXT UNIQUE NOT NULL,
                    department TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'student',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS parcels (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    reg_no TEXT NOT NULL,
                    tracking_no TEXT NOT NULL,
                    courier_name TEXT NOT NULL,
                    arrival_date TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (reg_no) REFERENCES users(reg_no) ON DELETE CASCADE
                )
            ''')

            # Seed admin if missing
            cursor.execute("SELECT * FROM users WHERE reg_no = 'ADMIN001'")
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO users (name, reg_no, department, phone, email, password, role)
                    VALUES ('System Admin', 'ADMIN001', 'Administration', '9876543210', 'admin@college.edu', 'admin123', 'admin')
                ''')

            # Seed sample student if missing
            cursor.execute("SELECT * FROM users WHERE reg_no = 'REG202401'")
            if not cursor.fetchone():
                cursor.execute('''
                    INSERT INTO users (name, reg_no, department, phone, email, password, role)
                    VALUES ('John Doe', 'REG202401', 'Computer Applications (MCA)', '9876543211', 'john@student.edu', 'student123', 'student')
                ''')
                cursor.execute('''
                    INSERT INTO parcels (reg_no, tracking_no, courier_name, arrival_date, status)
                    VALUES ('REG202401', 'TRK987654321', 'Amazon Transport', '2025-05-10', 'Pending')
                ''')
                cursor.execute('''
                    INSERT INTO parcels (reg_no, tracking_no, courier_name, arrival_date, status)
                    VALUES ('REG202401', 'TRK123456789', 'Blue Dart', '2025-05-08', 'Collected')
                ''')

            conn.commit()

        conn.close()


def query_db(query, args=(), one=False, commit=False):
    conn, db_type = Database.get_connection()
    if db_type == 'mysql':
        with conn.cursor() as cursor:
            # Replace SQLite ? with %s for MySQL
            mysql_query = query.replace('?', '%s')
            cursor.execute(mysql_query, args)
            if commit:
                conn.commit()
                res = cursor.lastrowid
            else:
                res = cursor.fetchall()
                if one:
                    res = res[0] if res else None
        conn.close()
        return res
    else:
        # SQLite execution
        cursor = conn.cursor()
        cursor.execute(query, args)
        if commit:
            conn.commit()
            res = cursor.lastrowid
        else:
            rv = cursor.fetchall()
            res = [dict(row) for row in rv]
            if one:
                res = res[0] if res else None
        conn.close()
        return res


# Decorators
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash('Admin authorization required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


def student_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'student':
            flash('Student access required.', 'danger')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function


# Initialize Database
Database.init_db()


# Routes
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        reg_no = request.form.get('reg_no', '').strip().upper()
        department = request.form.get('department', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')

        if not name or not reg_no or not department or not phone or not email or not password:
            flash('All fields are required.', 'danger')
            return redirect(url_for('register'))

        # Check existing user
        existing = query_db("SELECT id FROM users WHERE reg_no = ? OR email = ?", (reg_no, email), one=True)
        if existing:
            flash('Register Number or Email already registered!', 'danger')
            return redirect(url_for('register'))

        query_db(
            "INSERT INTO users (name, reg_no, department, phone, email, password, role) VALUES (?, ?, ?, ?, ?, ?, 'student')",
            (name, reg_no, department, phone, email, password),
            commit=True
        )

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('login'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form.get('identifier', '').strip()
        password = request.form.get('password', '')

        user = query_db(
            "SELECT * FROM users WHERE reg_no = ? OR email = ?",
            (identifier.upper(), identifier.lower()),
            one=True
        )

        if user and user['password'] == password:
            session['user_id'] = user['id']
            session['name'] = user['name']
            session['reg_no'] = user['reg_no']
            session['role'] = user['role']
            session['email'] = user['email']

            flash(f"Welcome back, {user['name']}!", 'success')
            if user['role'] == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('student_dashboard'))
        else:
            flash('Invalid login credentials!', 'danger')
            return redirect(url_for('login'))

    return render_template('login.html')


@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('login'))


# Admin Routes
@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    search_query = request.args.get('search', '').strip()
    status_filter = request.args.get('status', '').strip()

    sql = """
        SELECT p.*, u.name as student_name, u.department, u.phone
        FROM parcels p
        LEFT JOIN users u ON p.reg_no = u.reg_no
        WHERE 1=1
    """
    params = []

    if search_query:
        sql += " AND (p.reg_no LIKE ? OR p.tracking_no LIKE ? OR p.courier_name LIKE ? OR u.name LIKE ?)"
        term = f"%{search_query}%"
        params.extend([term, term, term, term])

    if status_filter:
        sql += " AND p.status = ?"
        params.append(status_filter)

    sql += " ORDER BY p.id DESC"

    parcels = query_db(sql, params)

    # Statistics
    total_parcels = query_db("SELECT COUNT(*) as count FROM parcels", one=True)['count']
    pending_parcels = query_db("SELECT COUNT(*) as count FROM parcels WHERE status = 'Pending'", one=True)['count']
    collected_parcels = query_db("SELECT COUNT(*) as count FROM parcels WHERE status = 'Collected'", one=True)['count']
    total_students = query_db("SELECT COUNT(*) as count FROM users WHERE role = 'student'", one=True)['count']

    students = query_db("SELECT reg_no, name, department FROM users WHERE role = 'student' ORDER BY name ASC")

    today_date = datetime.now().strftime('%Y-%m-%d')

    return render_template(
        'admin_dashboard.html',
        parcels=parcels,
        students=students,
        total_parcels=total_parcels,
        pending_parcels=pending_parcels,
        collected_parcels=collected_parcels,
        total_students=total_students,
        search_query=search_query,
        status_filter=status_filter,
        today_date=today_date
    )


@app.route('/admin/add_parcel', methods=['POST'])
@admin_required
def add_parcel():
    reg_no = request.form.get('reg_no', '').strip().upper()
    tracking_no = request.form.get('tracking_no', '').strip()
    courier_name = request.form.get('courier_name', '').strip()
    arrival_date = request.form.get('arrival_date', '').strip()
    status = request.form.get('status', 'Pending').strip()

    if not reg_no or not tracking_no or not courier_name or not arrival_date:
        flash('All fields are required to add a parcel.', 'danger')
        return redirect(url_for('admin_dashboard'))

    # Verify student exists
    student = query_db("SELECT id FROM users WHERE reg_no = ? AND role = 'student'", (reg_no,), one=True)
    if not student:
        flash(f"Student with Register Number '{reg_no}' was not found in the system. Please register the student first.", 'warning')
        return redirect(url_for('admin_dashboard'))

    query_db(
        "INSERT INTO parcels (reg_no, tracking_no, courier_name, arrival_date, status) VALUES (?, ?, ?, ?, ?)",
        (reg_no, tracking_no, courier_name, arrival_date, status),
        commit=True
    )

    flash('Parcel entry added successfully!', 'success')
    return redirect(url_for('admin_dashboard'))


@app.route('/admin/update_status/<int:parcel_id>', methods=['POST'])
@admin_required
def update_status(parcel_id):
    new_status = request.form.get('status', '').strip()
    if new_status in ['Pending', 'Collected']:
        query_db("UPDATE parcels SET status = ? WHERE id = ?", (new_status, parcel_id), commit=True)
        flash(f'Parcel status updated to {new_status}.', 'success')
    else:
        flash('Invalid status provided.', 'danger')

    return redirect(url_for('admin_dashboard'))


@app.route('/admin/students')
@admin_required
def admin_students():
    students = query_db("""
        SELECT u.*,
               (SELECT COUNT(*) FROM parcels p WHERE p.reg_no = u.reg_no) as total_parcels,
               (SELECT COUNT(*) FROM parcels p WHERE p.reg_no = u.reg_no AND p.status = 'Pending') as pending_parcels
        FROM users u
        WHERE u.role = 'student'
        ORDER BY u.id DESC
    """)
    return render_template('admin_students.html', students=students)


# Student Routes
@app.route('/student/dashboard')
@student_required
def student_dashboard():
    reg_no = session.get('reg_no')

    parcels = query_db(
        "SELECT * FROM parcels WHERE reg_no = ? ORDER BY id DESC",
        (reg_no,)
    )

    pending_count = sum(1 for p in parcels if p['status'] == 'Pending')
    collected_count = sum(1 for p in parcels if p['status'] == 'Collected')

    has_pending = pending_count > 0

    return render_template(
        'student_dashboard.html',
        parcels=parcels,
        pending_count=pending_count,
        collected_count=collected_count,
        has_pending=has_pending
    )


if __name__ == '__main__':
    app.run(debug=True, port=5000)
