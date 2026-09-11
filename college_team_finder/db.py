import os
import sqlite3
import pymysql

# Database connection parameters for XAMPP MySQL
MYSQL_HOST = os.getenv("MYSQL_HOST", "localhost")
MYSQL_USER = os.getenv("MYSQL_USER", "root")
MYSQL_PASSWORD = os.getenv("MYSQL_PASSWORD", "")
MYSQL_DB = os.getenv("MYSQL_DB", "college_team_finder")

DB_MODE = "sqlite"  # 'mysql' or 'sqlite'
SQLITE_DB_PATH = os.path.join(os.path.dirname(__file__), "college_team_finder.db")

class SQLiteWrapper:
    """Wrapper around sqlite3 connection to provide a pymysql-compatible DictCursor interface."""
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return SQLiteCursorWrapper(self._conn.cursor())

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

class SQLiteCursorWrapper:
    def __init__(self, cursor):
        self._cursor = cursor

    def execute(self, query, params=None):
        # Convert MySQL %s placeholder to SQLite ?
        query_sqlite = query.replace("%s", "?")
        # Support AUTO_INCREMENT -> AUTOINCREMENT syntax if needed
        if params is None:
            return self._cursor.execute(query_sqlite)
        return self._cursor.execute(query_sqlite, params)

    def fetchone(self):
        row = self._cursor.fetchone()
        if row is None:
            return None
        if isinstance(row, sqlite3.Row):
            return dict(row)
        return row

    def fetchall(self):
        rows = self._cursor.fetchall()
        if not rows:
            return []
        if isinstance(rows[0], sqlite3.Row):
            return [dict(r) for r in rows]
        return rows

    @property
    def lastrowid(self):
        return self._cursor.lastrowid

    def close(self):
        self._cursor.close()

def get_db():
    global DB_MODE
    try:
        conn = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DB,
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=2
        )
        DB_MODE = "mysql"
        return conn
    except Exception:
        DB_MODE = "sqlite"
        conn = sqlite3.connect(SQLITE_DB_PATH)
        conn.row_factory = sqlite3.Row
        return SQLiteWrapper(conn)

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    if DB_MODE == "sqlite":
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tbl_admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tbl_students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            reg_no TEXT NOT NULL UNIQUE,
            department TEXT NOT NULL,
            skills TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tbl_teams (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_name TEXT NOT NULL,
            project_title TEXT NOT NULL,
            leader_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (leader_id) REFERENCES tbl_students(id) ON DELETE CASCADE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tbl_team_members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            team_id INTEGER NOT NULL,
            student_id INTEGER NOT NULL,
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (team_id) REFERENCES tbl_teams(id) ON DELETE CASCADE,
            FOREIGN KEY (student_id) REFERENCES tbl_students(id) ON DELETE CASCADE
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS tbl_team_requests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            message TEXT DEFAULT '',
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (sender_id) REFERENCES tbl_students(id) ON DELETE CASCADE,
            FOREIGN KEY (receiver_id) REFERENCES tbl_students(id) ON DELETE CASCADE
        )
        """)

        cursor.execute("SELECT * FROM tbl_admin WHERE username = ?", ("admin",))
        if not cursor.fetchone():
            cursor.execute("INSERT INTO tbl_admin (username, password) VALUES (?, ?)", ("admin", "admin123"))

        conn.commit()
    else:
        # MySQL initialization if needed
        pass

    cursor.close()
    conn.close()

if __name__ == "__main__":
    init_db()
    print(f"Database initialized successfully in {DB_MODE} mode.")
