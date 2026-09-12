import pytest
import sys
import os
from datetime import datetime, timedelta

# Add parent dir to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app
from db import execute_query

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    # Clean DB state for tests
    execute_query("DELETE FROM bookings", commit=True)
    execute_query("DELETE FROM users WHERE email != 'admin@college.edu'", commit=True)

    with app.test_client() as client:
        yield client

def test_login_admin(client):
    response = client.post('/login', data={
        'email': 'admin@college.edu',
        'password': 'admin123'
    }, follow_redirects=True)
    assert response.status_code == 200
    assert b'Booking Requests' in response.data or b'Welcome back' in response.data

def test_student_registration_and_login(client):
    # Register
    reg_response = client.post('/register', data={
        'name': 'Test Student',
        'register_number': 'TEST202501',
        'department': 'Computer Applications (MCA)',
        'email': 'teststudent@college.edu',
        'password': 'password123'
    }, follow_redirects=True)
    assert reg_response.status_code == 200
    assert b'Registration successful' in reg_response.data

    # Login
    login_response = client.post('/login', data={
        'email': 'teststudent@college.edu',
        'password': 'password123'
    }, follow_redirects=True)
    assert login_response.status_code == 200
    assert b'Student Dashboard' in login_response.data

def test_slot_booking_and_duplicate_prevention(client):
    # First register student
    client.post('/register', data={
        'name': 'Test Student',
        'register_number': 'TEST202501',
        'department': 'Computer Applications (MCA)',
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })

    # Login student
    client.post('/login', data={
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })

    target_date = (datetime.today() + timedelta(days=1)).strftime('%Y-%m-%d')

    # Submit booking
    book_resp = client.post('/book-slot', data={
        'lab_id': '1',
        'time_slot_id': '1',
        'booking_date': target_date,
        'purpose': 'AI Research Experiment'
    }, follow_redirects=True)
    assert book_resp.status_code == 200
    assert b'submitted successfully' in book_resp.data

    # Duplicate booking attempt
    dup_resp = client.post('/book-slot', data={
        'lab_id': '1',
        'time_slot_id': '1',
        'booking_date': target_date,
        'purpose': 'Duplicate Test'
    }, follow_redirects=True)
    assert dup_resp.status_code == 200
    assert b'already booked or requested' in dup_resp.data or b'already have a booking request' in dup_resp.data

def test_slot_availability(client):
    client.post('/register', data={
        'name': 'Test Student',
        'register_number': 'TEST202501',
        'department': 'Computer Applications (MCA)',
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })
    client.post('/login', data={
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })
    target_date = (datetime.today() + timedelta(days=1)).strftime('%Y-%m-%d')

    avail_resp = client.get(f'/availability?date={target_date}')
    assert avail_resp.status_code == 200
    assert b'Check Slot Availability' in avail_resp.data

def test_admin_approval_rejection_flow(client):
    # Register & Login student to create booking
    client.post('/register', data={
        'name': 'Test Student',
        'register_number': 'TEST202501',
        'department': 'Computer Applications (MCA)',
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })
    client.post('/login', data={
        'email': 'teststudent@college.edu',
        'password': 'password123'
    })
    target_date = (datetime.today() + timedelta(days=1)).strftime('%Y-%m-%d')
    client.post('/book-slot', data={
        'lab_id': '1',
        'time_slot_id': '1',
        'booking_date': target_date,
        'purpose': 'AI Research Experiment'
    })

    # Logout and Login admin
    client.get('/logout')
    client.post('/login', data={
        'email': 'admin@college.edu',
        'password': 'admin123'
    })

    # Fetch pending booking
    booking = execute_query("SELECT id FROM bookings WHERE status = 'Pending' LIMIT 1", fetch_one=True)
    assert booking is not None

    booking_id = booking['id']

    # Approve booking
    approve_resp = client.post(f'/admin/bookings/{booking_id}/action', data={
        'action': 'Approve'
    }, follow_redirects=True)
    assert approve_resp.status_code == 200
    assert b'approved' in approve_resp.data.lower()

    # Verify status in database
    updated_booking = execute_query("SELECT status FROM bookings WHERE id = %s", (booking_id,), fetch_one=True)
    assert updated_booking['status'] == 'Approved'

def test_admin_lab_management(client):
    client.post('/login', data={
        'email': 'admin@college.edu',
        'password': 'admin123'
    })

    # Add Lab
    add_resp = client.post('/admin/labs', data={
        'action': 'add',
        'lab_name': 'Robotics Lab',
        'lab_code': 'ROBO-101',
        'capacity': '25',
        'location': 'Block D, Ground Floor'
    }, follow_redirects=True)
    assert add_resp.status_code == 200
    assert b'Lab added successfully' in add_resp.data

    # Delete Lab
    created_lab = execute_query("SELECT id FROM labs WHERE lab_code = 'ROBO-101'", fetch_one=True)
    assert created_lab is not None

    del_resp = client.post('/admin/labs', data={
        'action': 'delete',
        'lab_id': created_lab['id']
    }, follow_redirects=True)
    assert del_resp.status_code == 200
    assert b'Lab deleted successfully' in del_resp.data
