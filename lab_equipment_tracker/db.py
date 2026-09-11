import sqlite3
import os
try:
    import pymysql
    import pymysql.cursors
    HAS_PYMYSQL = True
except ImportError:
    HAS_PYMYSQL = False

MYSQL_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '',
    'database': 'lab_equipment_db',
    'charset': 'utf8mb4',
    'cursorclass': pymysql.cursors.DictCursor if HAS_PYMYSQL else None
}

DB_FILE = os.path.join(os.path.dirname(__file__), 'lab_equipment.db')

class DictRow(dict):
    """Row wrapper that allows attribute access like row.id or row['id']"""
    def __getattr__(self, name):
        try:
            return self[name]
        except KeyError:
            raise AttributeError(f"'DictRow' object has no attribute '{name}'")

class SQLiteCursorWrapper:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=()):
        # Convert MySQL placeholders '%s' to SQLite placeholders '?'
        sqlite_query = query.replace('%s', '?')
        # Convert AUTO_INCREMENT to AUTOINCREMENT for SQLite if needed
        sqlite_query = sqlite_query.replace('AUTO_INCREMENT', 'AUTOINCREMENT')
        # Convert ON DUPLICATE KEY UPDATE to OR IGNORE for SQLite seed
        if 'ON DUPLICATE KEY UPDATE' in sqlite_query:
            sqlite_query = sqlite_query.split('ON DUPLICATE KEY UPDATE')[0].replace('INSERT INTO', 'INSERT OR IGNORE INTO')

        self.cursor.execute(sqlite_query, params)
        return self

    def fetchone(self):
        row = self.cursor.fetchone()
        if row is None:
            return None
        return DictRow(dict(row))

    def fetchall(self):
        rows = self.cursor.fetchall()
        return [DictRow(dict(row)) for row in rows]

    @property
    def lastrowid(self):
        return self.cursor.lastrowid

    @property
    def rowcount(self):
        return self.cursor.rowcount

class SQLiteConnWrapper:
    def __init__(self, conn):
        self.conn = conn

    def cursor(self):
        return SQLiteCursorWrapper(self.conn.cursor())

    def commit(self):
        self.conn.commit()

    def close(self):
        self.conn.close()

def get_db_connection():
    """Try connecting to MySQL (XAMPP). If it fails or PyMySQL is unavailable, fallback to SQLite."""
    if HAS_PYMYSQL:
        try:
            conn = pymysql.connect(**MYSQL_CONFIG)
            return conn
        except Exception:
            pass

    # Fallback to SQLite
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return SQLiteConnWrapper(conn)

def init_db():
    """Initialize database tables if they do not exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            username VARCHAR(50) NOT NULL UNIQUE,
            password VARCHAR(255) NOT NULL,
            full_name VARCHAR(100) NOT NULL,
            role VARCHAR(20) NOT NULL DEFAULT 'staff',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
    """)

    # Create complaints table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id INTEGER PRIMARY KEY AUTO_INCREMENT,
            user_id INT NOT NULL,
            equipment_name VARCHAR(100) NOT NULL,
            lab_name VARCHAR(100) NOT NULL,
            equipment_id VARCHAR(50) NOT NULL,
            problem_desc TEXT NOT NULL,
            date_reported DATE NOT NULL,
            status VARCHAR(20) NOT NULL DEFAULT 'Pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );
    """)

    # Check if default admin exists
    cursor.execute("SELECT * FROM users WHERE username = %s", ('admin',))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, password, full_name, role)
            VALUES (%s, %s, %s, %s)
        """, ('admin', 'admin123', 'Lab Administrator', 'admin'))

    # Check if default staff exists
    cursor.execute("SELECT * FROM users WHERE username = %s", ('staff1',))
    if not cursor.fetchone():
        cursor.execute("""
            INSERT INTO users (username, password, full_name, role)
            VALUES (%s, %s, %s, %s)
        """, ('staff1', 'staff123', 'John Doe (Lab Assistant)', 'staff'))

    conn.commit()
    conn.close()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully!")
