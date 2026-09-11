import pymysql
import sqlite3
import os

DB_HOST = os.environ.get('MYSQL_HOST', 'localhost')
DB_USER = os.environ.get('MYSQL_USER', 'root')
DB_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
DB_NAME = os.environ.get('MYSQL_DB', 'student_certificate_db')
DB_PORT = int(os.environ.get('MYSQL_PORT', 3306))

USE_SQLITE = False

class SQLiteConnectionWrapper:
    """Wrapper around sqlite3 connection to provide PyMySQL cursor interface."""
    def __init__(self, db_path='student_certificate.db'):
        self.db_path = db_path
        self._init_sqlite_tables()

    def _get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_sqlite_tables(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                register_no TEXT UNIQUE NOT NULL,
                department TEXT NOT NULL,
                password TEXT NOT NULL,
                role TEXT DEFAULT 'student',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS certificate_requests (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                certificate_id TEXT UNIQUE,
                user_id INTEGER NOT NULL,
                certificate_type TEXT NOT NULL,
                purpose TEXT NOT NULL,
                status TEXT DEFAULT 'Pending',
                rejection_reason TEXT,
                qr_code_path TEXT,
                requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                processed_at DATETIME,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        # Insert admin if not exists
        cursor.execute("SELECT id FROM users WHERE register_no = 'ADMIN001' OR email = 'admin@college.edu'")
        if not cursor.fetchone():
            cursor.execute('''
                INSERT INTO users (full_name, email, register_no, department, password, role)
                VALUES ('System Admin', 'admin@college.edu', 'ADMIN001', 'Administration', 'admin123', 'admin')
            ''')
        conn.commit()
        conn.close()

    def cursor(self, cursor_type=None):
        return SQLiteCursor(self._get_conn())

class SQLiteCursor:
    def __init__(self, conn):
        self.conn = conn
        self.cursor = conn.cursor()
        self.lastrowid = None

    def execute(self, query, args=None):
        # Convert MySQL %s placeholder to SQLite ?
        sqlite_query = query.replace('%s', '?')
        if args:
            self.cursor.execute(sqlite_query, args)
        else:
            self.cursor.execute(sqlite_query)
        self.conn.commit()
        self.lastrowid = self.cursor.lastrowid
        return self

    def fetchone(self):
        row = self.cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [dict(r) for r in rows]

    def close(self):
        self.cursor.close()
        self.conn.close()

def get_db_connection():
    global USE_SQLITE
    if not USE_SQLITE:
        try:
            connection = pymysql.connect(
                host=DB_HOST,
                user=DB_USER,
                password=DB_PASSWORD,
                database=DB_NAME,
                port=DB_PORT,
                cursorclass=pymysql.cursors.DictCursor,
                connect_timeout=2
            )
            return connection
        except Exception as e:
            # Fallback to SQLite if MySQL connection fails
            USE_SQLITE = True
            return SQLiteConnectionWrapper()
    else:
        return SQLiteConnectionWrapper()
