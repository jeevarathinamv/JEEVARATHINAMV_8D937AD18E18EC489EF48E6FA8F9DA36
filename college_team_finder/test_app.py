import os
import sys
import pytest

# Add parent directory to python path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app import app, get_db, init_db

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret_key'

    # Reset tables for clean test environment
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DROP TABLE IF EXISTS tbl_team_requests")
    cursor.execute("DROP TABLE IF EXISTS tbl_team_members")
    cursor.execute("DROP TABLE IF EXISTS tbl_teams")
    cursor.execute("DROP TABLE IF EXISTS tbl_students")
    cursor.execute("DROP TABLE IF EXISTS tbl_admin")
    conn.commit()
    cursor.close()
    conn.close()

    init_db()

    with app.test_client() as client:
        yield client

def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Find Your Ideal Project Teammates' in response.data

def test_student_registration_and_login(client):
    # Register Student 1
    res_reg1 = client.post('/register', data={
        'name': 'Alice Smith',
        'reg_no': 'CS001',
        'department': 'Computer Science & Engineering',
        'skills': 'Python, Flask, React',
        'email': 'alice@college.edu',
        'password': 'password123'
    }, follow_redirects=True)
    assert b'Registration successful' in res_reg1.data or b'login' in res_reg1.data.lower()

    # Register Student 2
    res_reg2 = client.post('/register', data={
        'name': 'Bob Davis',
        'reg_no': 'IT002',
        'department': 'Information Technology',
        'skills': 'Java, MySQL, Android',
        'email': 'bob@college.edu',
        'password': 'password123'
    }, follow_redirects=True)
    assert b'Registration successful' in res_reg2.data or b'login' in res_reg2.data.lower()

    # Login Student 1
    res_login = client.post('/login', data={
        'email': 'alice@college.edu',
        'password': 'password123'
    }, follow_redirects=True)
    assert b'Welcome back, Alice Smith' in res_login.data

def test_profile_view_and_update(client):
    # Register & Login Student 1
    client.post('/register', data={
        'name': 'Alice Smith', 'reg_no': 'CS001', 'department': 'Computer Science & Engineering',
        'skills': 'Python, Flask', 'email': 'alice@college.edu', 'password': 'password123'
    })
    client.post('/login', data={'email': 'alice@college.edu', 'password': 'password123'})

    # View Profile
    res_profile = client.get('/profile')
    assert res_profile.status_code == 200
    assert b'Alice Smith' in res_profile.data
    assert b'CS001' in res_profile.data

    # Update Profile
    res_update = client.post('/profile', data={
        'department': 'Computer Science & Engineering',
        'skills': 'Python, Flask, PyTorch, AI'
    }, follow_redirects=True)
    assert b'Profile updated successfully' in res_update.data
    assert b'PyTorch' in res_update.data

def test_find_members_and_send_request(client):
    # Register Alice & Bob
    client.post('/register', data={
        'name': 'Alice Smith', 'reg_no': 'CS001', 'department': 'Computer Science & Engineering',
        'skills': 'Python, Flask', 'email': 'alice@college.edu', 'password': 'password123'
    })
    client.post('/register', data={
        'name': 'Bob Davis', 'reg_no': 'IT002', 'department': 'Information Technology',
        'skills': 'Java, MySQL, Android', 'email': 'bob@college.edu', 'password': 'password123'
    })

    # Login Alice
    client.post('/login', data={'email': 'alice@college.edu', 'password': 'password123'})

    # Search for Bob by skill
    res_search = client.get('/find_members?skill=Java')
    assert res_search.status_code == 200
    assert b'Bob Davis' in res_search.data

    # Find Bob's ID
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tbl_students WHERE email = %s", ('bob@college.edu',))
    bob = cursor.fetchone()
    cursor.close()
    conn.close()

    # Send team request to Bob
    res_req = client.post(f'/send_request/{bob["id"]}', data={'message': 'Join my project!'}, follow_redirects=True)
    assert b'Team request sent successfully' in res_req.data

def test_team_creation_and_request_accept(client):
    # Register Alice & Bob
    client.post('/register', data={
        'name': 'Alice Smith', 'reg_no': 'CS001', 'department': 'Computer Science & Engineering',
        'skills': 'Python, Flask', 'email': 'alice@college.edu', 'password': 'password123'
    })
    client.post('/register', data={
        'name': 'Bob Davis', 'reg_no': 'IT002', 'department': 'Information Technology',
        'skills': 'Java, MySQL, Android', 'email': 'bob@college.edu', 'password': 'password123'
    })

    # Login Alice
    client.post('/login', data={'email': 'alice@college.edu', 'password': 'password123'})

    # Alice sends request to Bob
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tbl_students WHERE email = %s", ('bob@college.edu',))
    bob = cursor.fetchone()
    cursor.close()
    conn.close()
    client.post(f'/send_request/{bob["id"]}', data={'message': 'Join my project!'})

    # Alice creates team
    res_team = client.post('/create_team', data={
        'team_name': 'Code Ninjas',
        'project_title': 'Smart Campus Portal'
    }, follow_redirects=True)
    assert b'created successfully' in res_team.data

    # Login Bob
    client.get('/logout')
    client.post('/login', data={'email': 'bob@college.edu', 'password': 'password123'})

    # Check incoming team request
    res_teams_page = client.get('/teams')
    assert b'Alice Smith' in res_teams_page.data

    # Get request ID
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tbl_team_requests WHERE receiver_id = (SELECT id FROM tbl_students WHERE email = 'bob@college.edu')")
    req = cursor.fetchone()
    cursor.close()
    conn.close()

    # Accept request
    res_accept = client.get(f'/respond_request/{req["id"]}/accept', follow_redirects=True)
    assert b'Request accepted' in res_accept.data
    assert b'Code Ninjas' in res_accept.data

def test_admin_module(client):
    # Register Bob
    client.post('/register', data={
        'name': 'Bob Davis', 'reg_no': 'IT002', 'department': 'Information Technology',
        'skills': 'Java, MySQL', 'email': 'bob@college.edu', 'password': 'password123'
    })

    # Admin login
    res_admin_login = client.post('/admin/login', data={
        'username': 'admin',
        'password': 'admin123'
    }, follow_redirects=True)
    assert b'Admin logged in successfully' in res_admin_login.data
    assert b'Registered Students List' in res_admin_login.data

    # Delete Student Bob
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM tbl_students WHERE email = %s", ('bob@college.edu',))
    bob = cursor.fetchone()
    cursor.close()
    conn.close()

    res_del_student = client.post(f'/admin/delete_student/{bob["id"]}', follow_redirects=True)
    assert b'Student deleted successfully' in res_del_student.data
