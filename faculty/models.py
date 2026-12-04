"""
Faculty Profile model with employee ID regex validation
and teaching-related utility methods.
"""

import re
from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class FacultyProfile(models.Model):
    """
    Extended profile for users with role='faculty'.
    Linked via OneToOneField to CustomUser.
    """
    DEPARTMENT_CHOICES = (
        ('Computer Science', 'Computer Science'),
        ('Electronics', 'Electronics'),
        ('Mechanical', 'Mechanical'),
        ('Civil', 'Civil'),
        ('Electrical', 'Electrical'),
    )

    DESIGNATION_CHOICES = (
        ('Professor', 'Professor'),
        ('Associate Professor', 'Associate Professor'),
        ('Assistant Professor', 'Assistant Professor'),
        ('Lecturer', 'Lecturer'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='faculty_profile'
    )
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    designation = models.CharField(max_length=50, choices=DESIGNATION_CHOICES)
    phone = models.CharField(max_length=15)
    specialization = models.CharField(max_length=100)
    date_of_joining = models.DateField()
    qualification = models.CharField(max_length=100)

    class Meta:
        ordering = ['employee_id']
        verbose_name = 'Faculty Profile'
        verbose_name_plural = 'Faculty Profiles'

    def __str__(self):
        return f"{self.employee_id} - {self.get_full_name()}"

    def get_full_name(self):
        return f"{self.user.first_name} {self.user.last_name}"

    def clean(self):
        """Model-level validation."""
        super().clean()
        # Regex validation for employee ID
        if self.employee_id and not re.match(r'^FAC\d{4,10}$', self.employee_id):
            raise ValidationError({
                'employee_id': 'Employee ID must start with "FAC" followed by '
                               '4-10 digits. Example: FAC20230001'
            })
        # Phone regex validation
        if self.phone and not re.match(r'^\+?\d{10,15}$', self.phone):
            raise ValidationError({
                'phone': 'Phone number must be 10-15 digits, optionally starting with +'
            })
        # Date of joining must not be in the future
        if self.date_of_joining and self.date_of_joining > date.today():
            raise ValidationError({
                'date_of_joining': 'Date of joining cannot be in the future.'
            })

    def get_subjects(self):
        """Return all subjects taught by this faculty member."""
        return self.subjects.all()

    def get_student_count(self):
        """Return total unique students across all subjects."""
        from students.models import StudentProfile
        return StudentProfile.objects.filter(
            subjects__faculty=self
        ).distinct().count()
