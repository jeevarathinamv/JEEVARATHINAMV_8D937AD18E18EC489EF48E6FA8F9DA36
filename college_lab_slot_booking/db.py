import os
import sqlite3
import pymysql
from pymysql.cursors import DictCursor
from werkzeug.security import generate_password_hash

DB_HOST = os.environ.get('DB_HOST', 'localhost')
DB_USER = os.environ.get('DB_USER', 'root')
DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
DB_NAME = os.environ.get('DB_NAME', 'lab_booking_db')

SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), 'college_lab_slot_booking.db')

def get_db():
    """Attempt MySQL connection first; fallback to SQLite if MySQL is unavailable."""
    try:
        conn = pymysql.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            database=DB_NAME,
            cursorclass=DictCursor,
            autocommit=True
        )
        return conn, False
    except Exception:
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn, True

def execute_query(query, params=(), fetch_one=False, fetch_all=False, commit=False):
    """Execute query helper supporting both PyMySQL (%s) and SQLite (?) placeholders."""
    conn, is_sqlite = get_db()
    try:
        cursor = conn.cursor()
        if is_sqlite:
            formatted_query = query.replace('%s', '?')
            cursor.execute(formatted_query, params)
        else:
            cursor.execute(query, params)

        if commit and is_sqlite:
            conn.commit()

        if fetch_one:
            res = cursor.fetchone()
            return dict(res) if res else None
        if fetch_all:
            res = cursor.fetchall()
            return [dict(r) for r in res] if res else []
        return cursor
    finally:
        conn.close()

def init_db():
    """Initialize database tables and default admin/labs/slots if not already present."""
    # Attempt MySQL DB Creation if MySQL server is running
    try:
        conn = pymysql.connect(host=DB_HOST, user=DB_USER, password=DB_PASSWORD)
        cursor = conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}")
        conn.close()
    except Exception:
        pass

    # Default admin setup
    admin_email = 'admin@college.edu'
    admin_password = generate_password_hash('admin123')

    try:
        conn, is_sqlite = get_db()
        cursor = conn.cursor()

        if is_sqlite:
            cursor.executescript('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    register_number TEXT UNIQUE,
                    department TEXT,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'student',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS labs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lab_name TEXT NOT NULL,
                    lab_code TEXT UNIQUE NOT NULL,
                    capacity INTEGER DEFAULT 30,
                    location TEXT
                );

                CREATE TABLE IF NOT EXISTS time_slots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    slot_label TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    lab_id INTEGER NOT NULL,
                    time_slot_id INTEGER NOT NULL,
                    booking_date DATE NOT NULL,
                    purpose TEXT NOT NULL,
                    status TEXT DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (lab_id) REFERENCES labs(id) ON DELETE CASCADE,
                    FOREIGN KEY (time_slot_id) REFERENCES time_slots(id) ON DELETE CASCADE
                );
            ''')
            conn.commit()
        else:
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    register_number VARCHAR(50) UNIQUE,
                    department VARCHAR(100),
                    email VARCHAR(120) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    role VARCHAR(20) NOT NULL DEFAULT 'student',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS labs (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    lab_name VARCHAR(100) NOT NULL,
                    lab_code VARCHAR(50) UNIQUE NOT NULL,
                    capacity INT DEFAULT 30,
                    location VARCHAR(100)
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS time_slots (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    slot_label VARCHAR(50) NOT NULL
                )
            ''')
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS bookings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT NOT NULL,
                    lab_id INT NOT NULL,
                    time_slot_id INT NOT NULL,
                    booking_date DATE NOT NULL,
                    purpose TEXT NOT NULL,
                    status VARCHAR(20) DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                    FOREIGN KEY (lab_id) REFERENCES labs(id) ON DELETE CASCADE,
                    FOREIGN KEY (time_slot_id) REFERENCES time_slots(id) ON DELETE CASCADE
                )
            ''')

        # Insert Admin User
        admin_check = execute_query("SELECT * FROM users WHERE email = %s", (admin_email,), fetch_one=True)
        if not admin_check:
            execute_query(
                "INSERT INTO users (name, register_number, department, email, password, role) VALUES (%s, %s, %s, %s, %s, %s)",
                ('System Admin', 'ADMIN001', 'IT/CS', admin_email, admin_password, 'admin'),
                commit=True
            )

        # Insert Default Labs if empty
        labs_check = execute_query("SELECT COUNT(*) as count FROM labs", fetch_one=True)
        if labs_check and labs_check['count'] == 0:
            default_labs = [
                ('Advanced Computing Lab', 'ACL-101', 40, 'Block A, 1st Floor'),
                ('AI & Data Science Lab', 'ADL-202', 35, 'Block B, 2nd Floor'),
                ('Web Development Lab', 'WDL-303', 30, 'Block C, Ground Floor')
            ]
            for lab in default_labs:
                execute_query(
                    "INSERT INTO labs (lab_name, lab_code, capacity, location) VALUES (%s, %s, %s, %s)",
                    lab,
                    commit=True
                )

        # Insert Default Time Slots if empty
        slots_check = execute_query("SELECT COUNT(*) as count FROM time_slots", fetch_one=True)
        if slots_check and slots_check['count'] == 0:
            default_slots = [
                ('09:00 AM - 11:00 AM',),
                ('11:15 AM - 01:15 PM',),
                ('02:00 PM - 04:00 PM',),
                ('04:15 PM - 06:15 PM',)
            ]
            for slot in default_slots:
                execute_query(
                    "INSERT INTO time_slots (slot_label) VALUES (%s)",
                    slot,
                    commit=True
                )

    finally:
        if 'conn' in locals() and conn:
            conn.close()
