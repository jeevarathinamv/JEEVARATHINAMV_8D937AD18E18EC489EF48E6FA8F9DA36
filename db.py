import os
import sqlite3
import pymysql

DB_NAME = "student_id_db"
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASS = os.getenv("MYSQL_PASSWORD", "")
SQLITE_DB_PATH = "student_id.db"

def get_connection():
    """Attempt MySQL connection via PyMySQL, fallback to SQLite if MySQL is unavailable."""
    try:
        conn = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASS,
            database=DB_NAME,
            cursorclass=pymysql.cursors.DictCursor,
            autocommit=True
        )
        return conn, "mysql"
    except Exception:
        # Fallback to SQLite
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return conn, "sqlite"

def execute_db(query, args=(), fetchone=False, fetchall=False, commit=True):
    conn, db_type = get_connection()
    try:
        cursor = conn.cursor()
        if db_type == "sqlite":
            query = query.replace("%s", "?")
        cursor.execute(query, args)
        if commit and db_type == "sqlite":
            conn.commit()

        if fetchone:
            row = cursor.fetchone()
            return dict(row) if row else None
        elif fetchall:
            rows = cursor.fetchall()
            return [dict(r) for r in rows]

        last_id = cursor.lastrowid
        return last_id
    finally:
        conn.close()

def init_db():
    conn, db_type = get_connection()
    cursor = conn.cursor()

    if db_type == "mysql":
        # Tables created via database.sql if MySQL is running
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INT AUTO_INCREMENT PRIMARY KEY,
                full_name VARCHAR(100) NOT NULL,
                register_number VARCHAR(50) UNIQUE,
                department VARCHAR(100),
                email VARCHAR(100) UNIQUE NOT NULL,
                phone VARCHAR(20),
                password VARCHAR(255) NOT NULL,
                role ENUM('student', 'admin') DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS id_requests (
                id INT AUTO_INCREMENT PRIMARY KEY,
                student_id INT NOT NULL,
                card_type ENUM('New ID Card', 'Lost ID Card', 'Damaged ID Card') NOT NULL,
                reason TEXT NOT NULL,
                status ENUM('Pending', 'Approved', 'Ready', 'Issued', 'Rejected') DEFAULT 'Pending',
                admin_remark TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
    else: # SQLite
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                register_number TEXT UNIQUE,
                department TEXT,
                email TEXT UNIQUE NOT NULL,
                phone TEXT,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'student',
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS id_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER NOT NULL,
                card_type TEXT NOT NULL,
                reason TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                admin_remark TEXT,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        conn.commit()

    conn.close()

    # Seed Admin User
    admin = execute_db("SELECT * FROM users WHERE email = %s", ("admin@college.edu",), fetchone=True)
    if not admin:
        execute_db("""
            INSERT INTO users (full_name, register_number, department, email, phone, password, role)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
        """, ('System Admin', 'ADMIN001', 'Administration', 'admin@college.edu', '9876543210', 'admin123', 'admin'))

if __name__ == "__main__":
    init_db()
    print("Database initialized successfully.")
