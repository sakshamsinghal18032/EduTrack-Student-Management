"""
Unit tests for subject models, validation, and views.
"""

from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.test import TestCase, Client
from django.urls import reverse

from subjects.models import Subject

User = get_user_model()


class SubjectModelTest(TestCase):
    """Test Subject validation rules."""

    def setUp(self):
        self.subject = Subject(
            code='CS201',
            name='Data Structures',
            credits=4,
            semester=3,
            department='Computer Science'
        )

    def test_valid_subject_clean(self):
        try:
            self.subject.clean()
        except ValidationError:
            self.fail("clean() raised ValidationError unexpectedly!")

    def test_invalid_code_regex(self):
        self.subject.code = 'invalid_code'
        with self.assertRaises(ValidationError):
            self.subject.clean()


class SubjectViewsTest(TestCase):
    """Test subject list and detail views."""

    def setUp(self):
        self.client = Client()
        self.admin = User.objects.create_user(username='adm', email='adm@edu.com', password='pwd', role='admin')
        self.subject = Subject.objects.create(
            code='CS301',
            name='Database Management Systems',
            credits=4,
            semester=3,
            department='Computer Science'
        )

    def test_subject_list_view(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('subjects:list'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CS301')

    def test_subject_detail_view(self):
        self.client.login(username='adm', password='pwd')
        response = self.client.get(reverse('subjects:detail', kwargs={'pk': self.subject.pk}))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'CS301')
