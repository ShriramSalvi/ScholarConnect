import unittest
import time
from app import app
from database import init_db
from seed_data import seed
from recommender import evaluate_scholarship_match
from auth_utils import hash_pw, verify_pw, sync_student_eligibility_notifications

class ScholarConnectTestCase(unittest.TestCase):
    def setUp(self):
        app.config['TESTING'] = True
        self.client = app.test_client()
        seed()

    def test_salted_password_hashing(self):
        pw = "superSecretPassword123"
        hashed = hash_pw(pw)
        self.assertNotEqual(pw, hashed)
        self.assertTrue(hashed.startswith("pbkdf2:sha256:"))
        self.assertTrue(verify_pw(pw, hashed))
        self.assertFalse(verify_pw("wrongPassword", hashed))

    def test_homepage(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'ScholarConnect', response.data)
        self.assertIn(b'JSPM RSCOE', response.data)
        # Verify no demo shortcuts on public page
        self.assertNotIn(b'Quick Demo:', response.data)

    def test_scholarships_list_and_search(self):
        response = self.client.get('/scholarships?q=Tata')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Tata Capital Pankh', response.data)

    def test_recommender_algorithm(self):
        student_mock = {
            'marks_current': 85.0,
            'annual_income': 180000.0,
            'category': 'OBC',
            'gender': 'Male',
            'current_education_level': 'Undergraduate',
            'state': 'Maharashtra',
            'rural_urban': 'Rural'
        }
        scholarship_mock = {
            'min_percentage': 60.0,
            'max_annual_income': 250000.0,
            'eligible_categories': 'All',
            'eligible_genders': 'All',
            'eligible_education_levels': 'Undergraduate,Diploma',
            'eligible_states': 'All India',
            'rural_preference': 1
        }
        result = evaluate_scholarship_match(student_mock, scholarship_mock)
        self.assertTrue(result['is_eligible'])
        self.assertGreaterEqual(result['score'], 90)

    def test_student_login_notifications_and_session(self):
        # Login with email & password
        login_res = self.client.post('/login', data={
            'email': 'anand@student.in',
            'password': 'student123'
        }, follow_redirects=True)
        self.assertEqual(login_res.status_code, 200)
        self.assertIn(b'Anand Ankade', login_res.data)

        # Access dashboard
        dash_res = self.client.get('/student/dashboard')
        self.assertEqual(dash_res.status_code, 200)
        self.assertIn(b'ScholarConnect', dash_res.data)

        # Access applications tracker
        apps_res = self.client.get('/student/my-applications')
        self.assertEqual(apps_res.status_code, 200)
        self.assertIn(b'Application Tracking Pipeline', apps_res.data)

        # Access award receipt
        receipt_res = self.client.get('/student/application/APP-2026-8801/receipt')
        self.assertEqual(receipt_res.status_code, 200)
        self.assertIn(b'Official Financial Assistance Grant Receipt', receipt_res.data)

    def test_google_auth_sso(self):
        response = self.client.get('/google?email=purva@student.in', follow_redirects=True)
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Purva Deshmukh', response.data)

    def test_admin_registered_users_directory(self):
        # Login as admin
        self.client.post('/login', data={
            'email': 'admin@scholarship.gov.in',
            'password': 'admin123'
        }, follow_redirects=True)

        # Access registered users directory
        users_res = self.client.get('/admin/users')
        self.assertEqual(users_res.status_code, 200)
        self.assertIn(b'Registered Students Directory', users_res.data)
        self.assertIn(b'Anand Ankade', users_res.data)
        self.assertIn(b'RBT23ET003', users_res.data)

    def test_api_live_match(self):
        response = self.client.post('/api/live-match', json={
            'marks': 85,
            'income': 180000,
            'category': 'OBC',
            'gender': 'Male',
            'education_level': 'Undergraduate',
            'state': 'Maharashtra',
            'rural_urban': 'Rural'
        })
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertEqual(data['status'], 'success')
        self.assertGreater(data['count'], 0)

if __name__ == '__main__':
    unittest.main()
