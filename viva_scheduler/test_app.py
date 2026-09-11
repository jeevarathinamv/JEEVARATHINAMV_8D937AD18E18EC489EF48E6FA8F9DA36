import pytest
import os
import sys
from werkzeug.security import generate_password_hash

# Append viva_scheduler path to sys.path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from db import get_db_connection

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'
    with app.test_client() as client:
        yield client

def test_public_schedule_page(client):
    """Test public schedule page renders correctly."""
    response = client.get('/schedule')
    assert response.status_code == 200
    assert b"College Viva & Project Review Schedule" in response.data

def test_login_page_get(client):
    """Test login page GET request."""
    response = client.get('/login')
    assert response.status_code == 200
    assert b"Portal Login" in response.data

def test_student_registration_and_login(client):
    """Test student registration, login, slot submission, admin scheduling, and guide grading."""
    test_reg_no = "TEST2025001"

    conn = get_db_connection()
    cursor = conn.cursor()

    # Clean previous student record if exists
    cursor.execute("SELECT id FROM students WHERE register_number = %s", (test_reg_no,))
    st = cursor.fetchone()
    if st:
        cursor.execute("DELETE FROM students WHERE id = %s", (st['id'],))
        conn.commit()

    cursor.execute("SELECT id FROM users WHERE username = %s", (test_reg_no,))
    u = cursor.fetchone()
    if u:
        cursor.execute("DELETE FROM users WHERE id = %s", (u['id'],))
        conn.commit()

    # Ensure admin user exists with valid hash for test
    cursor.execute("SELECT * FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                       ('admin', generate_password_hash('admin123'), 'admin'))
        conn.commit()

    # Ensure guide user exists with valid hash for test
    cursor.execute("SELECT * FROM users WHERE username = 'Dr. Aris'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO users (username, password, role) VALUES (%s, %s, %s)",
                       ('Dr. Aris', generate_password_hash('guide123'), 'guide'))
        conn.commit()

    cursor.close()
    conn.close()

    # 1. Student Registration
    reg_data = {
        'student_name': 'Test Student',
        'register_number': test_reg_no,
        'project_title': 'Test Viva Project',
        'guide_name': 'Dr. Test Guide',
        'password': 'testpassword'
    }
    reg_response = client.post('/register', data=reg_data, follow_redirects=True)
    assert reg_response.status_code == 200
    assert b"Registration successful" in reg_response.data

    # 2. Student Login
    login_response = client.post('/login', data={
        'username': test_reg_no,
        'password': 'testpassword'
    }, follow_redirects=True)
    assert login_response.status_code == 200
    assert b"Welcome, TEST2025001!" in login_response.data
    assert b"Student Details" in login_response.data

    # 3. Preferred Date Submission
    slot_response = client.post('/student/dashboard', data={
        'preferred_date': '2025-05-15'
    }, follow_redirects=True)
    assert slot_response.status_code == 200
    assert b"Preferred viva date updated successfully" in slot_response.data

    # Fetch newly created student ID
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM students WHERE register_number = %s", (test_reg_no,))
    student = cursor.fetchone()
    student_id = str(student['id'])
    cursor.close()
    conn.close()

    # 4. Admin Login and Schedule Assignment
    admin_login = client.post('/login', data={
        'username': 'admin',
        'password': 'admin123'
    }, follow_redirects=True)
    assert admin_login.status_code == 200

    assign_response = client.post('/admin/dashboard', data={
        'student_id': student_id,
        'viva_date': '2025-05-15',
        'time_slot': '10:00 AM - 10:30 AM',
        'panel_members': 'Dr. Test Guide, Prof. Admin'
    }, follow_redirects=True)
    assert assign_response.status_code == 200
    assert b"Viva slot assigned successfully!" in assign_response.data

    # 5. Guide Login and Evaluation
    guide_login = client.post('/login', data={
        'username': 'Dr. Aris',
        'password': 'guide123'
    }, follow_redirects=True)
    assert guide_login.status_code == 200

    eval_response = client.post('/guide/dashboard', data={
        'student_id': student_id,
        'marks': '92.5',
        'remarks': 'Excellent project presentation and smooth Q&A session.',
        'mark_completed': '1'
    }, follow_redirects=True)
    assert eval_response.status_code == 200
    assert b"Evaluation and remarks submitted successfully." in eval_response.data

    # 6. Verify Schedule Table Displays Completed Status
    schedule_resp = client.get('/schedule')
    assert schedule_resp.status_code == 200
    assert b"Test Student" in schedule_resp.data
    assert b"Completed" in schedule_resp.data
