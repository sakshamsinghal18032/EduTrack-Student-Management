"""
Unit tests for faculty model, validations, and management views.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from faculty.models import FacultyProfile

User = get_user_model()


class FacultyModelTest(TestCase):
    """Test FacultyProfile validation rules and methods."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='fac_test',
            email='fac_test@edutrack.edu',
            password='pwd',
            first_name='Anita',
            last_name='Test',
            role='faculty'
        )
        self.faculty = FacultyProfile.objects.create(
            user=self.user,
            employee_id='FAC20210001',
            department='Computer Science',
            designation='Professor',
            phone='+919876543001',
            specialization='Machine Learning',
            date_of_joining=date(2021, 6, 15),
            qualification='Ph.D.'
        )

    def test_valid_faculty_clean(self):
        try:
            self.faculty.clean()
        except ValidationError:
            self.fail("clean() raised ValidationError unexpectedly!")

    def test_invalid_employee_id_regex(self):
        self.faculty.employee_id = 'INVALID999'
        with self.assertRaises(ValidationError):
            self.faculty.clean()

    def test_future_joining_date_rejected(self):
        self.faculty.date_of_joining = date(2030, 1, 1)
        with self.assertRaises(ValidationError):
            self.faculty.clean()


class FacultyViewsTest(TestCase):
    """Test faculty views and RBAC."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm', email='adm@edu.com', password='pwd', role='admin')
        self.fac_user = User.objects.create_user(username='fac', email='fac@edu.com', password='pwd', role='faculty')
        self.faculty = FacultyProfile.objects.create(
            user=self.fac_user,
            employee_id='FAC20210002',
            department='Electronics',
            designation='Associate Professor',
            phone='+919876543002',
            specialization='VLSI',
            date_of_joining=date(2021, 1, 1),
            qualification='Ph.D.'
        )

    def test_faculty_list_as_admin(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('faculty:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'FAC20210002')

    def test_faculty_detail_view(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('faculty:detail', kwargs={'pk': self.faculty.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'FAC20210002')
