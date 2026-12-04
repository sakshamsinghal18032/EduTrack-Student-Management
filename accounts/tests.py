"""
Unit tests for custom authentication, user roles, views, and RBAC decorators.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.test import TestCase, Client
from django.urls import reverse

from students.models import StudentProfile

User = get_user_model()


class CustomUserModelTest(TestCase):
    """Test CustomUser model roles and properties."""

    def test_create_admin_user(self):
        user = User.objects.create_user(
            username='admin_test',
            email='admin_test@edutrack.edu',
            password='password123',
            role='admin'
        )
        self.assertEqual(user.role, 'admin')
        self.assertTrue(user.is_admin)
        self.assertFalse(user.is_faculty)
        self.assertFalse(user.is_student)

    def test_create_faculty_user(self):
        user = User.objects.create_user(
            username='faculty_test',
            email='faculty_test@edutrack.edu',
            password='password123',
            role='faculty'
        )
        self.assertEqual(user.role, 'faculty')
        self.assertFalse(user.is_admin)
        self.assertTrue(user.is_faculty)
        self.assertFalse(user.is_student)

    def test_create_student_user(self):
        user = User.objects.create_user(
            username='student_test',
            email='student_test@edutrack.edu',
            password='password123',
            role='student'
        )
        self.assertEqual(user.role, 'student')
        self.assertFalse(user.is_admin)
        self.assertFalse(user.is_faculty)
        self.assertTrue(user.is_student)


class AuthViewsTest(TestCase):
    """Test login, logout, and profile views."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@edutrack.edu',
            password='testpassword123',
            first_name='Test',
            last_name='User',
            role='admin'
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse('accounts:login'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Sign In to Portal')

    def test_login_success(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'testpassword123',
        })
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/dashboard/')

    def test_login_invalid_password(self):
        response = self.client.post(reverse('accounts:login'), {
            'username': 'testuser',
            'password': 'wrongpassword',
        })
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Invalid username or password')

    def test_logout(self):
        self.client.login(username='testuser', password='testpassword123')
        response = self.client.get(reverse('accounts:logout'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('accounts:login'))

    def test_profile_requires_login(self):
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 302)

    def test_profile_authenticated(self):
        self.client.login(username='testuser', password='testpassword123')
        response = self.client.get(reverse('accounts:profile'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'testuser@edutrack.edu')


class RoleDecoratorsTest(TestCase):
    """Test admin_required and faculty_required access boundaries."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='admin_u', email='adm@edu.com', password='pwd', role='admin')
        self.faculty = User.objects.create_user(username='faculty_u', email='fac@edu.com', password='pwd', role='faculty')
        self.student = User.objects.create_user(username='student_u', email='stu@edu.com', password='pwd', role='student')
        self.student_profile = StudentProfile.objects.create(
            user=self.student,
            enrollment_number='CS20230099',
            date_of_birth=date(2004, 1, 1),
            gender='Male',
            phone='+919876543299',
            address='Hostel',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='O+',
            guardian_name='Guardian',
            guardian_phone='+919876543298'
        )

    def test_student_cannot_access_faculty_creation(self):
        self.client.login(username='student_u', password='pwd')
        response = self.client.get(reverse('faculty:create'))
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, reverse('dashboard:dashboard'))

    def test_admin_can_access_faculty_creation(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('faculty:create'))
        self.assertEqual(response.status_code, 200)
