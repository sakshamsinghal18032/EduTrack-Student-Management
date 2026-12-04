"""
Unit tests for student profile model, validations, views, and CSV export.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from attendance.models import AttendanceRecord
from examinations.models import Examination, Mark
from students.forms import StudentRegistrationForm
from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class StudentModelTest(TestCase):
    """Test StudentProfile model constraints, methods, and regex validation."""

    def setUp(self):
        self.user = User.objects.create_user(
            username='rahul.test',
            email='rahul.test@edutrack.edu',
            password='password123',
            first_name='Rahul',
            last_name='Test',
            role='student'
        )
        self.student = StudentProfile.objects.create(
            user=self.user,
            enrollment_number='CS20230001',
            date_of_birth=date(2004, 5, 15),
            gender='Male',
            phone='+919876543210',
            address='Room 101, Student Hostel',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='O+',
            guardian_name='Anil Test',
            guardian_phone='+919876543211'
        )

    def test_valid_student_clean(self):
        """Clean method should pass without raising ValidationError."""
        try:
            self.student.clean()
        except ValidationError:
            self.fail("clean() raised ValidationError unexpectedly!")

    def test_invalid_enrollment_number_regex(self):
        """Invalid enrollment number pattern should trigger ValidationError."""
        self.student.enrollment_number = 'invalid123'
        with self.assertRaises(ValidationError):
            self.student.clean()

    def test_future_dob_rejected(self):
        """Date of birth in the future should trigger ValidationError."""
        self.student.date_of_birth = date(2030, 1, 1)
        with self.assertRaises(ValidationError):
            self.student.clean()

    def test_invalid_phone_regex(self):
        """Non-numeric phone string should trigger ValidationError."""
        self.student.phone = 'abc123'
        with self.assertRaises(ValidationError):
            self.student.clean()

    def test_attendance_percentage_calculation(self):
        """Test attendance formula: (present + 0.5 * late) / total * 100."""
        subj = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science'
        )
        subj.students.add(self.student)

        # 4 sessions: 2 Present, 1 Late, 1 Absent
        # Expected: (2 + 0.5) / 4 * 100 = 62.5%
        AttendanceRecord.objects.create(student=self.student, subject=subj, date=date(2026, 10, 1), status='Present')
        AttendanceRecord.objects.create(student=self.student, subject=subj, date=date(2026, 10, 2), status='Present')
        AttendanceRecord.objects.create(student=self.student, subject=subj, date=date(2026, 10, 3), status='Late')
        AttendanceRecord.objects.create(student=self.student, subject=subj, date=date(2026, 10, 4), status='Absent')

        pct = self.student.get_attendance_percentage(subject=subj)
        self.assertEqual(pct, 62.5)


class StudentViewsTest(TestCase):
    """Test student views including CRUD, permissions, and CSV export."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='admin_u', email='admin@edu.com', password='pwd', role='admin')
        self.student_u = User.objects.create_user(username='stu_u', email='stu@edu.com', password='pwd', role='student')
        self.student = StudentProfile.objects.create(
            user=self.student_u,
            enrollment_number='CS20230002',
            date_of_birth=date(2004, 1, 1),
            gender='Female',
            phone='+919876543299',
            address='Hostel B',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='A+',
            guardian_name='Guardian',
            guardian_phone='+919876543298'
        )

    def test_student_list_as_admin(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('students:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CS20230002')

    def test_student_list_blocked_for_student_role(self):
        self.client.login(username='stu_u', password='pwd')
        response = self.client.get(reverse('students:list'))
        self.assertEqual(response.status_code, 302)

    def test_student_create_get_as_admin(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('students:create'))
        self.assertEqual(response.status_code, 200)

    def test_student_detail_view(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('students:detail', kwargs={'pk': self.student.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CS20230002')

    def test_student_report_view(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('students:report', kwargs={'pk': self.student.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Comprehensive Performance Report')

    def test_export_students_csv(self):
        self.client.login(username='admin_u', password='pwd')
        response = self.client.get(reverse('students:export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
        self.assertIn('CS20230002', response.content.decode('utf-8'))
