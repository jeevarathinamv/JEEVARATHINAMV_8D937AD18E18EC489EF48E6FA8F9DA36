import unittest
import os
import sys

# Ensure lab_equipment_tracker module can be imported
sys.path.insert(0, os.path.dirname(__file__))

import db
from app import app

class TestLabEquipmentTracker(unittest.TestCase):

    def setUp(self):
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        app.config['SECRET_KEY'] = 'test_secret_key'
        self.app = app.test_client()

        # Remove test database if exists to ensure total isolation between tests
        if os.path.exists(db.DB_FILE):
            os.remove(db.DB_FILE)

        # Re-initialize DB tables for isolation
        db.init_db()

    def tearDown(self):
        if os.path.exists(db.DB_FILE):
            try:
                os.remove(db.DB_FILE)
            except OSError:
                pass

    def login(self, username, password):
        return self.app.post('/login', data=dict(
            username=username,
            password=password
        ), follow_redirects=True)

    def logout(self):
        return self.app.get('/logout', follow_redirects=True)

    def test_login_logout(self):
        # Successful staff login
        response = self.login('staff1', 'staff123')
        self.assertIn(b'Welcome back', response.data)

        # Logout
        response = self.logout()
        self.assertIn(b'You have been logged out', response.data)

        # Invalid login
        response = self.login('invalid_user', 'wrong_pass')
        self.assertIn(b'Invalid username or password', response.data)

    def test_register_new_staff(self):
        response = self.app.post('/register', data=dict(
            full_name='Test Staff',
            username='teststaff',
            password='password123',
            confirm_password='password123'
        ), follow_redirects=True)
        self.assertIn(b'Registration successful', response.data)

        # Login with newly registered staff
        response = self.login('teststaff', 'password123')
        self.assertIn(b'Welcome back, Test Staff!', response.data)

    def test_report_and_view_complaint(self):
        # Login staff
        self.login('staff1', 'staff123')

        # Submit complaint
        response = self.app.post('/report', data=dict(
            equipment_name='Microscope X200',
            lab_name='Biology Lab 1',
            equipment_id='BIO-MIC-01',
            problem_desc='Lens cracked and focus knob jammed.',
            date_reported='2025-05-10'
        ), follow_redirects=True)
        self.assertIn(b'Equipment problem reported successfully', response.data)

        # View complaints page & verify record is present
        response = self.app.get('/complaints')
        self.assertIn(b'Microscope X200', response.data)
        self.assertIn(b'BIO-MIC-01', response.data)

        # Search filter test
        response = self.app.get('/complaints?search=Microscope')
        self.assertIn(b'Microscope X200', response.data)

        response = self.app.get('/complaints?search=NonExistentItem')
        self.assertIn(b'No complaints found', response.data)

    def test_admin_update_status_and_delete(self):
        # Create complaint as staff first
        self.login('staff1', 'staff123')
        self.app.post('/report', data=dict(
            equipment_name='Oscilloscope 50MHz',
            lab_name='Physics Lab',
            equipment_id='PHY-OSC-05',
            problem_desc='Display flickering.',
            date_reported='2025-05-10'
        ), follow_redirects=True)
        self.logout()

        # Login as Admin
        self.login('admin', 'admin123')

        # Admin view dashboard
        response = self.app.get('/admin/dashboard')
        self.assertIn(b'Oscilloscope 50MHz', response.data)

        # Get complaint ID from database
        conn = db.get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id FROM complaints WHERE equipment_id = %s", ('PHY-OSC-05',))
        complaint = cursor.fetchone()
        conn.close()

        self.assertIsNotNone(complaint)
        complaint_id = complaint['id']

        # Update status to 'In Repair'
        response = self.app.post(f'/admin/update_status/{complaint_id}', data=dict(
            status='In Repair'
        ), follow_redirects=True)
        self.assertIn(b'Complaint repair status updated successfully', response.data)

        # Verify status update in admin dashboard
        response = self.app.get('/admin/dashboard')
        self.assertIn(b'In Repair', response.data)

        # Delete complaint
        response = self.app.post(f'/admin/delete/{complaint_id}', follow_redirects=True)
        self.assertIn(b'Complaint record deleted successfully', response.data)

        # Verify record no longer appears in complaints list
        response = self.app.get('/admin/dashboard')
        self.assertNotIn(b'PHY-OSC-05', response.data)

if __name__ == '__main__':
    unittest.main()
