import pytest
from app import app
from db import init_db, get_db_connection

@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SECRET_KEY'] = 'test_secret'
    init_db()

    # Clean test student if present
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tbl_users WHERE email = %s", ('teststudent@college.edu',))
    conn.commit()
    conn.close()

    with app.test_client() as client:
        yield client

def test_public_pages(client):
    """Test public college portal pages."""
    for path in ['/', '/news', '/events', '/announcements', '/gallery']:
        res = client.get(path)
        assert res.status_code == 200, f"Failed loading {path}"
        assert b"Apex Institute" in res.data or b"APEX INSTITUTE" in res.data

def test_user_registration_and_login(client):
    """Test user registration, login, dashboard access, and logout."""
    # Register new user
    res = client.post('/register', data={
        'full_name': 'Test Student',
        'email': 'teststudent@college.edu',
        'phone': '9876543210',
        'password': 'studentpassword123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Registration successful" in res.data or b"Please log in" in res.data

    # Login with created user
    res = client.post('/login', data={
        'email': 'teststudent@college.edu',
        'password': 'studentpassword123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Student Dashboard" in res.data or b"Welcome back" in res.data

    # Access user dashboard
    res = client.get('/dashboard')
    assert res.status_code == 200
    assert b"Test Student" in res.data

    # Logout
    res = client.get('/logout', follow_redirects=True)
    assert res.status_code == 200
    assert b"logged out" in res.data

def test_admin_authentication_and_crud(client):
    """Test admin authentication and CRUD operations for News, Events, Announcements, and Gallery."""
    # Login as Admin
    res = client.post('/admin/login', data={
        'email': 'admin@college.edu',
        'password': 'admin123'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Admin Portal Dashboard" in res.data or b"Admin authentication successful" in res.data

    # Create News
    res = client.post('/admin/news', data={
        'title': 'Test Innovation Grant 2025',
        'category': 'Research',
        'content': 'Apex Institute receives 1 Million USD innovation research grant.',
        'image_url': 'https://images.unsplash.com/photo-1532094349884-543bc11b234d'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Test Innovation Grant 2025" in res.data

    # Edit News
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM tbl_news WHERE title = %s", ('Test Innovation Grant 2025',))
    news_item = cur.fetchone()
    conn.close()
    assert news_item is not None

    res = client.post(f'/admin/news/edit/{news_item["id"]}', data={
        'title': 'Updated Innovation Grant 2025',
        'category': 'Research',
        'content': 'Updated news content text.',
        'image_url': 'https://images.unsplash.com/photo-1532094349884-543bc11b234d'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Updated Innovation Grant 2025" in res.data

    # Delete News
    res = client.post(f'/admin/news/delete/{news_item["id"]}', follow_redirects=True)
    assert res.status_code == 200
    assert b"News article deleted" in res.data

    # Create Event
    res = client.post('/admin/events', data={
        'title': 'Annual Robotics Challenge 2025',
        'description': 'Inter-college robotics competition.',
        'event_date': '2025-06-15',
        'event_time': '10:00 AM',
        'location': 'Robotics Lab',
        'image_url': 'https://images.unsplash.com/photo-1504384308090-c894fdcc538d'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Annual Robotics Challenge 2025" in res.data

    # Create Announcement
    res = client.post('/admin/announcements', data={
        'title': 'Campus Maintenance Notice',
        'content': 'Campus Wi-Fi upgrade scheduled for Saturday.',
        'priority': 'High',
        'target_audience': 'All Campus Users'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"Campus Maintenance Notice" in res.data

    # Add Gallery Image
    res = client.post('/admin/gallery', data={
        'title': 'New Robotics Workshop',
        'category': 'Labs',
        'image_url': 'https://images.unsplash.com/photo-1581091226825-a6a2a5aee158'
    }, follow_redirects=True)
    assert res.status_code == 200
    assert b"New Robotics Workshop" in res.data

    # View Registered Users
    res = client.get('/admin/users')
    assert res.status_code == 200
    assert b"System Administrator" in res.data
