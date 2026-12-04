"""
Unit tests for examinations, auto-grading, and marks entry.
"""

from datetime import date
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from examinations.models import Examination, Mark
from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class ExaminationModelTest(TestCase):
    """Test Examination constraints and Mark auto-grading."""

    def setUp(self):
        self.user = User.objects.create_user(username='stu', email='s@edu.com', password='pwd', role='student')
        self.student = StudentProfile.objects.create(
            user=self.user,
            enrollment_number='CS20230009',
            date_of_birth=date(2004, 1, 1),
            gender='Male',
            phone='+919876543290',
            address='Hostel',
            department='Computer Science',
            current_semester=3,
            admission_date=date(2023, 8, 1),
            blood_group='O+',
            guardian_name='G',
            guardian_phone='+919876543291'
        )
        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science'
        )
        self.subject.students.add(self.student)
        self.exam = Examination.objects.create(
            name='Midterm 1',
            exam_type='Midterm',
            subject=self.subject,
            date=date.today(),
            total_marks=100,
            passing_marks=40
        )

    def test_passing_marks_exceeding_total_rejected(self):
        invalid_exam = Examination(
            name='Invalid Exam',
            exam_type='Quiz',
            subject=self.subject,
            date=date.today(),
            total_marks=50,
            passing_marks=60
        )
        with self.assertRaises(ValidationError):
            invalid_exam.clean()

    def test_marks_auto_grade_tiers(self):
        """Test auto-grading calculation logic on save."""
        # A+ (>=90%)
        m1 = Mark.objects.create(student=self.student, examination=self.exam, marks_obtained=95)
        self.assertEqual(m1.grade, 'A+')
        self.assertTrue(m1.is_pass)

        # B (60-69%)
        m1.marks_obtained = 65
        m1.save()
        self.assertEqual(m1.grade, 'B')

        # F (<40%)
        m1.marks_obtained = 35
        m1.save()
        self.assertEqual(m1.grade, 'F')
        self.assertFalse(m1.is_pass)


class ExaminationViewsTest(TestCase):
    """Test exam list and result views."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm', email='adm@edu.com', password='pwd', role='admin')
        self.subject = Subject.objects.create(
            code='CS201', name='Data Structures', credits=4, semester=3, department='Computer Science'
        )
        self.exam = Examination.objects.create(
            name='Midterm', exam_type='Midterm', subject=self.subject, date=date.today(),
            total_marks=50, passing_marks=20
        )

    def test_exam_list_view(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('examinations:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Midterm')

    def test_exam_results_view(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('examinations:results', kwargs={'pk': self.exam.pk}))
        self.assertEqual(response.status_code, 200)

    def test_export_marks_csv(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('examinations:export_csv'))
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'text/csv')
