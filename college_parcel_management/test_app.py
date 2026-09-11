import unittest
import os
import sys

# Ensure import app from directory
sys.path.insert(0, os.path.dirname(__file__))

from app import app, query_db, Database, SQLITE_DB_PATH


class CollegeParcelTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        app.config['SECRET_KEY'] = 'test_secret'
        self.client = app.test_client()

        # Remove sqlite db if exists to ensure clean state
        if os.path.exists(SQLITE_DB_PATH):
            try:
                os.remove(SQLITE_DB_PATH)
            except Exception:
                pass

        # Re-initialize DB tables for testing
        Database.init_db()

    def test_01_index_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'College Parcel Collection Management', response.data)

    def test_02_student_registration_and_login(self):
        # Register new student
        response = self.client.post('/register', data={
            'name': 'Test Student',
            'reg_no': 'TEST202501',
            'department': 'MCA',
            'phone': '9998887770',
            'email': 'teststudent@college.edu',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Registration successful!', response.data)

        # Login with new student
        response = self.client.post('/login', data={
            'identifier': 'TEST202501',
            'password': 'password123'
        }, follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Student Dashboard', response.data)

    def test_03_admin_login_and_add_parcel(self):
        # Admin login
        login_res = self.client.post('/login', data={
            'identifier': 'ADMIN001',
            'password': 'admin123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Admin Dashboard', login_res.data)

        # Add Parcel for REG202401
        add_res = self.client.post('/admin/add_parcel', data={
            'reg_no': 'REG202401',
            'tracking_no': 'TRACKTEST100',
            'courier_name': 'Express Cargo',
            'arrival_date': '2025-05-15',
            'status': 'Pending'
        }, follow_redirects=True)
        self.assertEqual(add_res.status_code, 200)
        self.assertIn(b'Parcel entry added successfully!', add_res.data)

        # Verify added parcel in database
        parcel = query_db("SELECT * FROM parcels WHERE tracking_no = ?", ('TRACKTEST100',), one=True)
        self.assertIsNotNone(parcel)
        self.assertEqual(parcel['status'], 'Pending')

    def test_04_parcel_status_update(self):
        # Admin login
        self.client.post('/login', data={
            'identifier': 'ADMIN001',
            'password': 'admin123'
        }, follow_redirects=True)

        # Find a parcel ID
        parcel = query_db("SELECT id FROM parcels WHERE reg_no = 'REG202401' LIMIT 1", one=True)
        self.assertIsNotNone(parcel)

        # Update status to Collected
        update_res = self.client.post(f"/admin/update_status/{parcel['id']}", data={
            'status': 'Collected'
        }, follow_redirects=True)
        self.assertEqual(update_res.status_code, 200)

        updated_parcel = query_db("SELECT status FROM parcels WHERE id = ?", (parcel['id'],), one=True)
        self.assertEqual(updated_parcel['status'], 'Collected')

    def test_05_student_parcel_view_and_notification(self):
        # Add a pending parcel for REG202401
        query_db(
            "INSERT INTO parcels (reg_no, tracking_no, courier_name, arrival_date, status) VALUES (?, ?, ?, ?, ?)",
            ('REG202401', 'NOTIFTEST999', 'DHL Express', '2025-05-16', 'Pending'),
            commit=True
        )

        # Login as student REG202401
        self.client.post('/login', data={
            'identifier': 'REG202401',
            'password': 'student123'
        }, follow_redirects=True)

        dashboard_res = self.client.get('/student/dashboard')
        self.assertEqual(dashboard_res.status_code, 200)
        self.assertIn(b'Parcel Received \xe2\x80\x93 Please Collect', dashboard_res.data)
        self.assertIn(b'NOTIFTEST999', dashboard_res.data)


if __name__ == '__main__':
    unittest.main()
