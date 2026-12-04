"""
Unit tests for role-based analytics dashboards.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from faculty.models import FacultyProfile
from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class DashboardViewsTest(TestCase):
    """Test role-based dashboard rendering and DB aggregations."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm', email='adm@edu.com', password='pwd', role='admin')
        self.fac_user = User.objects.create_user(username='fac', email='fac@edu.com', password='pwd', role='faculty')
        self.faculty = FacultyProfile.objects.create(
            user=self.fac_user, employee_id='FAC20210010', department='Computer Science',
            designation='Professor', phone='+919876543010', specialization='AI',
            date_of_joining=date(2021, 1, 1), qualification='Ph.D.'
        )

        self.stu_user = User.objects.create_user(username='stu', email='stu@edu.com', password='pwd', role='student')
        self.student = StudentProfile.objects.create(
            user=self.stu_user, enrollment_number='CS20230010', date_of_birth=date(2004, 1, 1),
            gender='Male', phone='+919876543210', address='Hostel', department='Computer Science',
            current_semester=3, admission_date=date(2023, 8, 1), blood_group='O+',
            guardian_name='G', guardian_phone='+919876543211'
        )

        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science',
            faculty=self.faculty
        )
        self.subject.students.add(self.student)

    def test_admin_dashboard_renders(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('dashboard:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Executive Analytics Dashboard')

    def test_faculty_dashboard_renders(self):
        self.client.login(username='fac', password='pwd')
        response = self.client.get(reverse('dashboard:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Faculty Portal')

    def test_student_dashboard_renders(self):
        self.client.login(username='stu', password='pwd')
        response = self.client.get(reverse('dashboard:dashboard'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Student Portal')

    def test_unauthenticated_dashboard_redirects_to_login(self):
        response = self.client.get(reverse('dashboard:dashboard'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/accounts/login/', response.url)
