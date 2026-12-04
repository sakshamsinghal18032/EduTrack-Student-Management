"""
Unit tests for EduTrack RESTful JSON API endpoints.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class APIEndpointsTest(TestCase):
    """Test API responses, authorization checks, and JSON structure."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm_api', email='adm@api.com', password='pwd', role='admin')
        self.student_u = User.objects.create_user(username='stu_api', email='stu@api.com', password='pwd', role='student')
        self.student = StudentProfile.objects.create(
            user=self.student_u,
            enrollment_number='CS20230050',
            date_of_birth=date(2004, 1, 1),
            gender='Male',
            phone='+919876543250',
            address='Hostel',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='O+',
            guardian_name='G',
            guardian_phone='+919876543251'
        )
        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science'
        )

    def test_unauthenticated_api_request_redirects_to_login(self):
        response = self.client.get(reverse('api:students'))
        self.assertEqual(response.status_code, 302)

    def test_students_api_as_admin(self):
        self.client.login(username='adm_api', password='pwd')
        response = self.client.get(reverse('api:students'))
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertIn('students', json_data)
        self.assertIn('count', json_data)

    def test_students_api_forbidden_for_student(self):
        self.client.login(username='stu_api', password='pwd')
        response = self.client.get(reverse('api:students'))
        self.assertEqual(response.status_code, 403)

    def test_subjects_api_accessible_by_all_authenticated_users(self):
        self.client.login(username='stu_api', password='pwd')
        response = self.client.get(reverse('api:subjects'))
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertIn('subjects', json_data)

    def test_dashboard_stats_api_as_admin(self):
        self.client.login(username='adm_api', password='pwd')
        response = self.client.get(reverse('api:dashboard_stats'))
        self.assertEqual(response.status_code, 200)
        json_data = response.json()
        self.assertIn('total_students', json_data)
        self.assertIn('department_distribution', json_data)
