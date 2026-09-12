import os
import unittest
import io
from app import app
from db import init_db, get_db

class StudentInternshipTrackerTestCase(unittest.TestCase):
    def setUp(self):
        os.environ['USE_SQLITE'] = '1'
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

        # Reset SQLite test database file before each test
        db_path = os.path.join(os.path.dirname(__file__), 'internship_tracker.db')
        if os.path.exists(db_path):
            try:
                os.remove(db_path)
            except OSError:
                pass
        init_db()

    def test_01_index_page(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Student Internship Document Tracker', response.data)

    def test_02_student_registration_and_login(self):
        # Register student
        reg_data = {
            'name': 'Alice Smith',
            'register_number': '21MCA005',
            'department': 'Computer Applications',
            'email': 'alice@college.edu',
            'password': 'password123',
            'confirm_password': 'password123'
        }
        res_reg = self.client.post('/register', data=reg_data, follow_redirects=True)
        self.assertEqual(res_reg.status_code, 200)
        self.assertIn(b'Registration successful', res_reg.data)

        # Login student
        login_data = {
            'email_or_reg': 'alice@college.edu',
            'password': 'password123'
        }
        res_login = self.client.post('/login', data=login_data, follow_redirects=True)
        self.assertEqual(res_login.status_code, 200)
        self.assertIn(b'Alice Smith', res_login.data)

    def test_03_admin_login(self):
        login_data = {
            'email_or_reg': 'admin@college.edu',
            'password': 'admin123'
        }
        res = self.client.post('/login', data=login_data, follow_redirects=True)
        self.assertEqual(res.status_code, 200)
        self.assertIn(b'Admin Dashboard', res.data)

    def test_04_application_submission_and_doc_upload(self):
        # Register and Login student
        self.client.post('/register', data={
            'name': 'Alice Smith',
            'register_number': '21MCA005',
            'department': 'Computer Applications',
            'email': 'alice@college.edu',
            'password': 'password123',
            'confirm_password': 'password123'
        })
        self.client.post('/login', data={'email_or_reg': 'alice@college.edu', 'password': 'password123'})

        # Submit Application
        app_data = {
            'company_name': 'TechCorp Systems',
            'internship_role': 'Software Engineering Intern',
            'start_date': '2025-06-01',
            'end_date': '2025-08-31',
            'application_date': '2025-05-15'
        }
        res_app = self.client.post('/student/apply', data=app_data, follow_redirects=True)
        self.assertEqual(res_app.status_code, 200)
        self.assertIn(b'Internship Application created successfully', res_app.data)

        # Upload Resume
        fake_file = (io.BytesIO(b"Dummy Resume Content"), 'resume.pdf')
        res_upload = self.client.post(
            '/student/upload/1',
            data={'resume': fake_file},
            content_type='multipart/form-data',
            follow_redirects=True
        )
        self.assertEqual(res_upload.status_code, 200)
        self.assertIn(b'Successfully uploaded 1 document', res_upload.data)

    def test_05_admin_verification_and_status_update(self):
        # Register and Submit Application
        self.client.post('/register', data={
            'name': 'Alice Smith',
            'register_number': '21MCA005',
            'department': 'Computer Applications',
            'email': 'alice@college.edu',
            'password': 'password123',
            'confirm_password': 'password123'
        })
        self.client.post('/login', data={'email_or_reg': 'alice@college.edu', 'password': 'password123'})
        self.client.post('/student/apply', data={
            'company_name': 'TechCorp Systems',
            'internship_role': 'Software Engineering Intern',
            'start_date': '2025-06-01',
            'end_date': '2025-08-31',
            'application_date': '2025-05-15'
        })
        fake_file = (io.BytesIO(b"Dummy Resume Content"), 'resume.pdf')
        self.client.post(
            '/student/upload/1',
            data={'resume': fake_file},
            content_type='multipart/form-data'
        )

        # Logout Student
        self.client.get('/logout')

        # Login as Admin
        self.client.post('/login', data={'email_or_reg': 'admin@college.edu', 'password': 'admin123'})

        # View application
        res_view = self.client.get('/admin/application/1')
        self.assertEqual(res_view.status_code, 200)
        self.assertIn(b'TechCorp Systems', res_view.data)

        # Verify Resume
        res_doc = self.client.post(
            '/admin/document/1/verify',
            data={'status': 'Verified', 'remarks': 'Resume is valid and formatted properly.', 'application_id': 1},
            follow_redirects=True
        )
        self.assertEqual(res_doc.status_code, 200)
        self.assertIn(b'Document status updated to Verified', res_doc.data)

        # Update Application Status to Approved
        res_status = self.client.post(
            '/admin/application/1/status',
            data={'status': 'Approved'},
            follow_redirects=True
        )
        self.assertEqual(res_status.status_code, 200)
        self.assertIn(b'Overall application status updated to Approved', res_status.data)

if __name__ == '__main__':
    unittest.main()
