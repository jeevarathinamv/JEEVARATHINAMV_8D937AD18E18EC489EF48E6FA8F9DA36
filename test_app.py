import pytest
import os
from app import app
from db import init_db, execute_db, SQLITE_DB_PATH

@pytest.fixture
def client():
    # Remove existing test sqlite db if exists to ensure clean state
    if os.path.exists(SQLITE_DB_PATH):
        try:
            os.remove(SQLITE_DB_PATH)
        except Exception:
            pass

    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    with app.test_client() as client:
        with app.app_context():
            init_db()
        yield client

def test_homepage(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b"Student ID Card Request & Replacement" in response.data

def test_student_registration_and_login(client):
    # Register new student
    reg_data = {
        'full_name': 'Alice Smith',
        'register_number': '21MCA099',
        'department': 'MCA',
        'email': 'alice@college.edu',
        'phone': '9876543211',
        'password': 'password123'
    }
    res_reg = client.post('/register', data=reg_data, follow_redirects=True)
    assert res_reg.status_code == 200
    assert b"Registration successful! Please login." in res_reg.data

    # Login student
    login_data = {
        'email': 'alice@college.edu',
        'password': 'password123'
    }
    res_login = client.post('/login', data=login_data, follow_redirects=True)
    assert res_login.status_code == 200
    assert b"Welcome back, Alice Smith!" in res_login.data
    assert b"21MCA099" in res_login.data

def test_id_card_request_workflow(client):
    # Register and login student Alice
    client.post('/register', data={
        'full_name': 'Bob Jones',
        'register_number': '21MCA100',
        'department': 'MCA',
        'email': 'bob@college.edu',
        'phone': '9876543212',
        'password': 'password123'
    }, follow_redirects=True)
    client.post('/login', data={'email': 'bob@college.edu', 'password': 'password123'}, follow_redirects=True)

    # Submit ID Card Request
    req_data = {
        'card_type': 'Lost ID Card',
        'reason': 'Lost my wallet during college trip'
    }
    res_req = client.post('/request/new', data=req_data, follow_redirects=True)
    assert res_req.status_code == 200
    assert b"ID Card request submitted successfully!" in res_req.data
    assert b"Lost ID Card" in res_req.data
    assert b"Pending" in res_req.data

def test_admin_approval_and_status_updates(client):
    # Register student & submit request
    client.post('/register', data={
        'full_name': 'Charlie Brown',
        'register_number': '21MCA101',
        'department': 'MCA',
        'email': 'charlie@college.edu',
        'phone': '9876543213',
        'password': 'password123'
    }, follow_redirects=True)
    client.post('/login', data={'email': 'charlie@college.edu', 'password': 'password123'}, follow_redirects=True)
    client.post('/request/new', data={
        'card_type': 'Damaged ID Card',
        'reason': 'Card snapped in half'
    }, follow_redirects=True)
    client.get('/logout')

    # Login Admin
    admin_login = {
        'email': 'admin@college.edu',
        'password': 'admin123'
    }
    res_admin = client.post('/admin/login', data=admin_login, follow_redirects=True)
    assert res_admin.status_code == 200
    assert b"Admin Portal" in res_admin.data
    assert b"21MCA101" in res_admin.data

    # Get created request ID
    req = execute_db("SELECT id FROM id_requests ORDER BY id DESC LIMIT 1", fetchone=True)
    assert req is not None
    req_id = req['id']

    # Update status to Approved
    res_update = client.post(f'/admin/request/{req_id}/update', data={
        'status': 'Approved',
        'admin_remark': 'Documents verified.'
    }, follow_redirects=True)
    assert res_update.status_code == 200
    assert b"status updated to" in res_update.data
    assert b"Approved" in res_update.data

    # Update status to Ready
    res_update_ready = client.post(f'/admin/request/{req_id}/update', data={
        'status': 'Ready',
        'admin_remark': 'Card printed and ready for collection.'
    }, follow_redirects=True)
    assert res_update_ready.status_code == 200
    assert b"status updated to" in res_update_ready.data
    assert b"Ready" in res_update_ready.data

    # Logout Admin
    client.get('/logout')

    # Student checks dashboard to see status
    client.post('/login', data={'email': 'charlie@college.edu', 'password': 'password123'}, follow_redirects=True)
    res_student_dash = client.get('/dashboard')
    assert b"Ready" in res_student_dash.data
    assert b"Card printed and ready for collection." in res_student_dash.data
