"""
Subject model representing academic courses with faculty
assignment and student enrollment (M2M).
"""

import re

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models
from django.db.models import Avg


class Subject(models.Model):
    """
    Academic subject/course with code, credits, and relationships
    to faculty (FK) and students (M2M).
    """
    DEPARTMENT_CHOICES = (
        ('Computer Science', 'Computer Science'),
        ('Electronics', 'Electronics'),
        ('Mechanical', 'Mechanical'),
        ('Civil', 'Civil'),
        ('Electrical', 'Electrical'),
    )

    code = models.CharField(max_length=15, unique=True)
    name = models.CharField(max_length=100)
    credits = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(6)]
    )
    semester = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(8)]
    )
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    faculty = models.ForeignKey(
        'faculty.FacultyProfile',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='subjects'
    )
    students = models.ManyToManyField(
        'students.StudentProfile',
        blank=True,
        related_name='subjects'
    )

    class Meta:
        ordering = ['code']
        verbose_name = 'Subject'
        verbose_name_plural = 'Subjects'

    def __str__(self):
        return f"{self.code} - {self.name}"

    def clean(self):
        """Model-level validation."""
        super().clean()
        # Regex validation for subject code
        if self.code and not re.match(r'^[A-Z]{2,4}\d{3,4}$', self.code):
            raise ValidationError({
                'code': 'Subject code must be 2-4 uppercase letters followed by '
                        '3-4 digits. Example: CS201'
            })

    def get_enrolled_count(self):
        """Return number of enrolled students."""
        return self.students.count()

    def get_class_average(self, exam=None):
        """Calculate class average marks for this subject or a specific exam."""
        from examinations.models import Mark
        marks = Mark.objects.filter(examination__subject=self)
        if exam:
            marks = marks.filter(examination=exam)
        result = marks.aggregate(avg=Avg('marks_obtained'))
        return round(float(result['avg'] or 0), 2)
