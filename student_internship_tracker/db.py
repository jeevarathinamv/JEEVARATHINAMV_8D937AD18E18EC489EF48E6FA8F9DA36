import os
import sqlite3
from werkzeug.security import generate_password_hash

# Configuration defaults for MySQL (XAMPP default)
MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
MYSQL_DB = os.environ.get('MYSQL_DB', 'internship_db')
MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))

USE_SQLITE = os.environ.get('USE_SQLITE', '0') == '1'

class DBWrapper:
    """Wrapper that provides dict-like cursor interface for both PyMySQL and SQLite."""
    def __init__(self, is_sqlite, conn):
        self.is_sqlite = is_sqlite
        self.conn = conn

    def cursor(self):
        if self.is_sqlite:
            cur = self.conn.cursor()
            return SQLiteCursorWrapper(cur)
        else:
            return self.conn.cursor()

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

class SQLiteCursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, args=None):
        # Convert MySQL %s placeholders to SQLite ? placeholders
        sqlite_query = query.replace('%s', '?')
        if args is None:
            return self.cursor.execute(sqlite_query)
        else:
            if isinstance(args, dict):
                return self.cursor.execute(sqlite_query, args)
            return self.cursor.execute(sqlite_query, tuple(args))

    def fetchone(self):
        row = self.cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [dict(r) for r in rows]

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

def get_db():
    if not USE_SQLITE:
        try:
            import pymysql
            import pymysql.cursors
            conn = pymysql.connect(
                host=MYSQL_HOST,
                user=MYSQL_USER,
                password=MYSQL_PASSWORD,
                database=MYSQL_DB,
                port=MYSQL_PORT,
                cursorclass=pymysql.cursors.DictCursor,
                autocommit=True
            )
            return DBWrapper(False, conn)
        except Exception as e:
            # Fallback to SQLite if MySQL is not running or unavailable
            pass

    # SQLite fallback
    db_path = os.path.join(os.path.dirname(__file__), 'internship_tracker.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return DBWrapper(True, conn)

def init_db():
    """Initializes the database schema (especially for SQLite fallback mode or initial setup)."""
    db_path = os.path.join(os.path.dirname(__file__), 'internship_tracker.db')
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            register_number TEXT UNIQUE,
            department TEXT,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS internship_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            company_name TEXT NOT NULL,
            internship_role TEXT NOT NULL,
            start_date DATE NOT NULL,
            end_date DATE NOT NULL,
            application_date DATE NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            application_id INTEGER NOT NULL,
            document_type TEXT NOT NULL,
            file_path TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending',
            remarks TEXT,
            uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (application_id) REFERENCES internship_applications(id) ON DELETE CASCADE
        )
    ''')

    # Default Admin User
    cursor.execute("SELECT id FROM users WHERE email = ?", ('admin@college.edu',))
    if not cursor.fetchone():
        hashed_pw = generate_password_hash('admin123')
        cursor.execute(
            "INSERT INTO users (name, register_number, department, email, password, role) VALUES (?, ?, ?, ?, ?, ?)",
            ('System Admin', 'ADMIN001', 'Administration', 'admin@college.edu', hashed_pw, 'admin')
        )

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully.")
