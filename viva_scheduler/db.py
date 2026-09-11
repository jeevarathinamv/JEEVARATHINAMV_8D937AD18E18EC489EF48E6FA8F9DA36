import os
import sqlite3
import pymysql
from pymysql.cursors import DictCursor

DB_NAME = "viva_scheduler_db"
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), "viva_scheduler.db")

class SQLiteDictConnection:
    """Wrapper around sqlite3 connection to mimic PyMySQL dict cursor behavior."""
    def __init__(self, db_path):
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row

    def cursor(self):
        return SQLiteDictCursor(self.conn.cursor())

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

class SQLiteDictCursor:
    """Wrapper around sqlite3 cursor to normalize SQL query format and dict responses."""
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, args=None):
        # Convert MySQL %s placeholder to SQLite ? placeholder
        normalized_query = query.replace("%s", "?")
        if args:
            return self.cursor.execute(normalized_query, args)
        return self.cursor.execute(normalized_query)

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

    def close(self):
        self.cursor.close()

def get_db_connection():
    """Returns a database connection (MySQL PyMySQL if available, else SQLite fallback)."""
    try:
        connection = pymysql.connect(
            host='localhost',
            user='root',
            password='',
            database=DB_NAME,
            cursorclass=DictCursor,
            connect_timeout=2
        )
        return connection
    except Exception:
        # Fallback to SQLite if MySQL/XAMPP server is not active
        conn = SQLiteDictConnection(SQLITE_DB_PATH)
        return conn

def init_sqlite_db():
    """Initializes SQLite database if SQLite fallback is active."""
    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            student_name TEXT NOT NULL,
            register_number TEXT UNIQUE NOT NULL,
            project_title TEXT NOT NULL,
            guide_name TEXT NOT NULL,
            preferred_date TEXT DEFAULT NULL,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schedules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER UNIQUE NOT NULL,
            viva_date TEXT NOT NULL,
            time_slot TEXT NOT NULL,
            panel_members TEXT NOT NULL,
            status TEXT DEFAULT 'Scheduled',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS evaluations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER UNIQUE NOT NULL,
            marks REAL DEFAULT NULL,
            remarks TEXT DEFAULT NULL,
            evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_id) REFERENCES students(id) ON DELETE CASCADE
        )
    ''')
    conn.commit()
    conn.close()

# Ensure SQLite DB structure is ready on import
init_sqlite_db()
