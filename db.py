import os
import sqlite3
import pymysql
from pymysql.cursors import DictCursor
from werkzeug.security import generate_password_hash

# Environment configuration
MYSQL_HOST = os.environ.get('MYSQL_HOST', 'localhost')
MYSQL_USER = os.environ.get('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.environ.get('MYSQL_PASSWORD', '')
MYSQL_DB = os.environ.get('MYSQL_DB', 'college_portal')
MYSQL_PORT = int(os.environ.get('MYSQL_PORT', 3306))

# Fallback SQLite DB path for local development/testing if MySQL is unavailable
SQLITE_DB_PATH = os.environ.get('SQLITE_DB_PATH', 'college_portal.db')

class DictSQLiteConnection:
    """Wrapper around sqlite3.Connection to provide dictionary-like cursor output matching PyMySQL DictCursor."""
    def __init__(self, sqlite_conn):
        self._conn = sqlite_conn

    def cursor(self):
        cur = self._conn.cursor()
        return DictSQLiteCursor(cur)

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()

class DictSQLiteCursor:
    def __init__(self, sqlite_cursor):
        self._cursor = sqlite_cursor

    def execute(self, query, args=None):
        # Convert MySQL %s placeholder to SQLite ? placeholder
        formatted_query = query.replace('%s', '?')
        if args is None:
            return self._cursor.execute(formatted_query)
        elif isinstance(args, dict):
            return self._cursor.execute(formatted_query, args)
        else:
            return self._cursor.execute(formatted_query, list(args))

    def fetchone(self):
        row = self._cursor.fetchone()
        if row is None:
            return None
        columns = [column[0] for column in self._cursor.description]
        return dict(zip(columns, row))

    def fetchall(self):
        rows = self._cursor.fetchall()
        if not rows:
            return []
        columns = [column[0] for column in self._cursor.description]
        return [dict(zip(columns, row)) for row in rows]

    def close(self):
        self._cursor.close()


def get_db_connection():
    """Attempt to establish PyMySQL connection. Fall back to SQLite if MySQL is unavailable."""
    try:
        conn = pymysql.connect(
            host=MYSQL_HOST,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DB,
            port=MYSQL_PORT,
            cursorclass=DictCursor,
            connect_timeout=2
        )
        return conn
    except Exception:
        # Fall back to SQLite
        sqlite_conn = sqlite3.connect(SQLITE_DB_PATH)
        return DictSQLiteConnection(sqlite_conn)


def init_db():
    """Initialize database tables and default seed data."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Determine database dialect
    is_sqlite = isinstance(conn, DictSQLiteConnection)

    if is_sqlite:
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL,
                phone TEXT,
                role TEXT DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_news (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'General',
                content TEXT NOT NULL,
                image_url TEXT,
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                event_date TEXT NOT NULL,
                event_time TEXT NOT NULL,
                location TEXT NOT NULL,
                image_url TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_announcements (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                priority TEXT DEFAULT 'Normal',
                target_audience TEXT DEFAULT 'All Students & Faculty',
                date_posted TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tbl_gallery (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT DEFAULT 'Campus',
                image_url TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()

        # Seed admin user if not existing
        cursor.execute("SELECT id FROM tbl_users WHERE email = %s", ('admin@college.edu',))
        if not cursor.fetchone():
            hashed_admin_pass = generate_password_hash('admin123')
            cursor.execute("""
                INSERT INTO tbl_users (full_name, email, password, phone, role)
                VALUES (%s, %s, %s, %s, %s)
            """, ('System Administrator', 'admin@college.edu', hashed_admin_pass, '9876543210', 'admin'))

        # Seed sample standard user if not existing
        cursor.execute("SELECT id FROM tbl_users WHERE email = %s", ('student@college.edu',))
        if not cursor.fetchone():
            hashed_user_pass = generate_password_hash('user123')
            cursor.execute("""
                INSERT INTO tbl_users (full_name, email, password, phone, role)
                VALUES (%s, %s, %s, %s, %s)
            """, ('John Doe', 'student@college.edu', hashed_user_pass, '9123456780', 'user'))

        # Seed sample news if empty
        cursor.execute("SELECT COUNT(*) as count FROM tbl_news")
        if cursor.fetchone()['count'] == 0:
            sample_news = [
                ('Apex Institute Receives NAAC A++ Grade Accreditation', 'Accreditation', 'Apex Institute of Technology & Management has been awarded the prestigious NAAC A++ grade with a CGPA of 3.82. This recognition highlights our commitment to excellence in education, cutting-edge research, and modern infrastructure.', 'https://images.unsplash.com/photo-1562774053-701939374585?auto=format&fit=crop&w=800&q=80'),
                ('Annual National Science & Innovation Expo 2025 Announced', 'Research', 'The Department of Research & Development is hosting the annual National Science Expo. Over 50 participating colleges will showcase breakthrough projects in AI, Robotics, Renewable Energy, and Biotechnology.', 'https://images.unsplash.com/photo-1532094349884-543bc11b234d?auto=format&fit=crop&w=800&q=80'),
                ('Placement Season 2024-25 Records 95% Placement Rate', 'Placements', 'Our campus recruitment drive concluded with outstanding success. Over 120 global corporations participated, offering maximum packages up to 45 LPA across Computer Science, Business, and Engineering disciplines.', 'https://images.unsplash.com/photo-1523240795612-9a054b0db644?auto=format&fit=crop&w=800&q=80')
            ]
            for title, cat, content, img in sample_news:
                cursor.execute("INSERT INTO tbl_news (title, category, content, image_url) VALUES (%s, %s, %s, %s)", (title, cat, content, img))

        # Seed sample events if empty
        cursor.execute("SELECT COUNT(*) as count FROM tbl_events")
        if cursor.fetchone()['count'] == 0:
            sample_events = [
                ('TechSpark International Hackathon 2025', 'Join 500+ student developers in a 36-hour coding challenge solving real-world challenges in AI, FinTech, and Smart Cities. Industry mentors and attractive cash prizes worth $10,000.', '2025-04-15', '09:00 AM - 06:00 PM', 'Main Auditorium & Innovation Lab', 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d?auto=format&fit=crop&w=800&q=80'),
                ('Annual Cultural Fest - Rhythm & Beats 2025', 'Experience 3 days of grand musical performances, dance competitions, battle of the bands, fashion shows, and celebrity guest nights.', '2025-05-10', '10:00 AM - 10:00 PM', 'Open Air Theatre & Central Lawns', 'https://images.unsplash.com/photo-1514525253161-7a46d19cd819?auto=format&fit=crop&w=800&q=80'),
                ('Global Education & Career Leadership Summit', 'Interact with international university delegates, industry leaders, and alumni guidance counselors regarding global master programs and career prospects.', '2025-05-22', '11:00 AM - 04:00 PM', 'Conference Center Hall A', 'https://images.unsplash.com/photo-1475721027785-f74eccf877e2?auto=format&fit=crop&w=800&q=80')
            ]
            for title, desc, edate, etime, loc, img in sample_events:
                cursor.execute("INSERT INTO tbl_events (title, description, event_date, event_time, location, image_url) VALUES (%s, %s, %s, %s, %s, %s)", (title, desc, edate, etime, loc, img))

        # Seed sample announcements if empty
        cursor.execute("SELECT COUNT(*) as count FROM tbl_announcements")
        if cursor.fetchone()['count'] == 0:
            sample_announcements = [
                ('Mid-Semester Examination Schedule Spring 2025', 'The detailed date sheet for the upcoming Mid-Semester Examinations (Spring Semester) has been published on the student portal. All examinations commence from April 20th.', 'High', 'All Undergraduate & Postgraduate Students'),
                ('Library Extended Hours During Examination Week', 'Central Library will remain open 24/7 starting next Monday to support students preparing for upcoming examinations. Digital resources and study pods are available.', 'Normal', 'All Students & Research Scholars'),
                ('Applications Open for Merit Scholarship 2025-26', 'Eligible students with CGPA above 8.5 can apply for the Institute Merit Scholarship scheme. Submit applications online before May 1st, 2025.', 'Normal', 'Eligible Undergraduate Students')
            ]
            for title, content, priority, audience in sample_announcements:
                cursor.execute("INSERT INTO tbl_announcements (title, content, priority, target_audience) VALUES (%s, %s, %s, %s)", (title, content, priority, audience))

        # Seed sample gallery if empty
        cursor.execute("SELECT COUNT(*) as count FROM tbl_gallery")
        if cursor.fetchone()['count'] == 0:
            sample_gallery = [
                ('State-of-the-Art Academic Building', 'Infrastructure', 'https://images.unsplash.com/photo-1541829070764-84a7d30dd3f3?auto=format&fit=crop&w=800&q=80'),
                ('Central Digital Library & Study Lounge', 'Library', 'https://images.unsplash.com/photo-1521587760476-6c12a4b040da?auto=format&fit=crop&w=800&q=80'),
                ('Advanced Artificial Intelligence Laboratory', 'Labs', 'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158?auto=format&fit=crop&w=800&q=80'),
                ('Annual Sports Complex & Athletics Arena', 'Sports', 'https://images.unsplash.com/photo-1534438327276-14e5300c3a48?auto=format&fit=crop&w=800&q=80'),
                ('Convocation Ceremony 2024', 'Events', 'https://images.unsplash.com/photo-1523050854058-8df90110c9f1?auto=format&fit=crop&w=800&q=80'),
                ('Student Innovation & Startup Incubator Hub', 'Campus', 'https://images.unsplash.com/photo-1522071820081-009f0129c71c?auto=format&fit=crop&w=800&q=80')
            ]
            for title, cat, img in sample_gallery:
                cursor.execute("INSERT INTO tbl_gallery (title, category, image_url) VALUES (%s, %s, %s)", (title, cat, img))

        conn.commit()

    conn.close()
