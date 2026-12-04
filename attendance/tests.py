"""
Unit tests for attendance tracking, calculations, and views.
"""

from datetime import date, timedelta
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from attendance.models import AttendanceRecord
from faculty.models import FacultyProfile
from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class AttendanceModelTest(TestCase):
    """Test AttendanceRecord model constraints."""

    def setUp(self):
        self.user = User.objects.create_user(username='stu', email='s@edu.com', password='pwd', role='student')
        self.student = StudentProfile.objects.create(
            user=self.user,
            enrollment_number='CS20230005',
            date_of_birth=date(2004, 1, 1),
            gender='Male',
            phone='+919876543201',
            address='Hostel',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='O+',
            guardian_name='G',
            guardian_phone='+919876543202'
        )
        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science'
        )
        self.subject.students.add(self.student)

    def test_future_attendance_date_rejected(self):
        future_rec = AttendanceRecord(
            student=self.student,
            subject=self.subject,
            date=date.today() + timedelta(days=5),
            status='Present'
        )
        with self.assertRaises(ValidationError):
            future_rec.clean()

    def test_student_not_enrolled_rejected(self):
        other_subj = Subject.objects.create(
            code='ME201', name='Thermo', credits=4, semester=3, department='Mechanical'
        )
        rec = AttendanceRecord(
            student=self.student,
            subject=other_subj,
            date=date.today(),
            status='Present'
        )
        with self.assertRaises(ValidationError):
            rec.clean()


class AttendanceViewsTest(TestCase):
    """Test attendance views and CSV export."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm', email='adm@edu.com', password='pwd', role='admin')
        self.fac_user = User.objects.create_user(username='fac', email='f@edu.com', password='pwd', role='faculty')
        self.faculty = FacultyProfile.objects.create(
            user=self.fac_user, employee_id='FAC20210009', department='Computer Science',
            designation='Professor', phone='+919876543009', specialization='Algorithms',
            date_of_joining=date(2021, 1, 1), qualification='Ph.D.'
        )
        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science',
            faculty=self.faculty
        )

    def test_mark_attendance_page_loads(self):
        self.client.login(username='fac', password='pwd')
        response = self.client.get(reverse('attendance:mark') + f'?subject={self.subject.pk}&date={date.today().isoformat()}')
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Daily Attendance Register')

    def test_attendance_report_page_loads(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('attendance:report') + f'?subject={self.subject.pk}')
        self.assertEqual(response.status_code, 200)

    def test_export_attendance_csv(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('attendance:export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
