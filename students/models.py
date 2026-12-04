"""
Student Profile model with enrollment number regex validation,
attendance calculation, and performance tracking methods.
"""

import re
from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db import models


class StudentProfile(models.Model):
    """
    Extended profile for users with role='student'.
    Linked via OneToOneField to CustomUser.
    """
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )

    DEPARTMENT_CHOICES = (
        ('Computer Science', 'Computer Science'),
        ('Electronics', 'Electronics'),
        ('Mechanical', 'Mechanical'),
        ('Civil', 'Civil'),
        ('Electrical', 'Electrical'),
    )

    BLOOD_GROUP_CHOICES = (
        ('A+', 'A+'), ('A-', 'A-'),
        ('B+', 'B+'), ('B-', 'B-'),
        ('O+', 'O+'), ('O-', 'O-'),
        ('AB+', 'AB+'), ('AB-', 'AB-'),
    )

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile'
    )
    enrollment_number = models.CharField(max_length=20, unique=True)
    date_of_birth = models.DateField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES)
    phone = models.CharField(max_length=15)
    address = models.TextField(max_length=250)
    department = models.CharField(max_length=50, choices=DEPARTMENT_CHOICES)
    current_semester = models.PositiveIntegerField(
        validators=[MinValueValidator(1), MaxValueValidator(8)]
    )
    admission_date = models.DateField()
    blood_group = models.CharField(max_length=5, choices=BLOOD_GROUP_CHOICES)
    guardian_name = models.CharField(max_length=100)
    guardian_phone = models.CharField(max_length=15)

    class Meta:
        ordering = ['enrollment_number']
        verbose_name = 'Student Profile'
        verbose_name_plural = 'Student Profiles'

    def __str__(self):
        return f"{self.enrollment_number} - {self.get_full_name()}"

    def get_full_name(self):
        return f"{self.user.first_name} {self.user.last_name}"

    def clean(self):
        """Model-level validation."""
        super().clean()
        # Regex validation for enrollment number
        if self.enrollment_number and not re.match(r'^[A-Z]{2,4}\d{4,10}$', self.enrollment_number):
            raise ValidationError({
                'enrollment_number': 'Enrollment number must be 2-4 uppercase letters '
                                     'followed by 4-10 digits. Example: CS20230001'
            })
        # Phone regex validation
        if self.phone and not re.match(r'^\+?\d{10,15}$', self.phone):
            raise ValidationError({
                'phone': 'Phone number must be 10-15 digits, optionally starting with +'
            })
        if self.guardian_phone and not re.match(r'^\+?\d{10,15}$', self.guardian_phone):
            raise ValidationError({
                'guardian_phone': 'Guardian phone must be 10-15 digits, optionally starting with +'
            })
        # Date of birth must be in the past
        if self.date_of_birth and self.date_of_birth >= date.today():
            raise ValidationError({
                'date_of_birth': 'Date of birth must be in the past.'
            })
        # Admission date must not be in the future
        if self.admission_date and self.admission_date > date.today():
            raise ValidationError({
                'admission_date': 'Admission date cannot be in the future.'
            })

    def get_attendance_percentage(self, subject=None):
        """
        Calculate attendance percentage. Late counts as half-present.
        Formula: (present + 0.5 * late) / total * 100
        """
        records = self.attendance_records.all()
        if subject:
            records = records.filter(subject=subject)

        total = records.count()
        if total == 0:
            return 0.0

        present = records.filter(status='Present').count()
        late = records.filter(status='Late').count()

        return round((present + 0.5 * late) / total * 100, 2)

    def get_overall_percentage(self):
        """Calculate overall marks percentage across all exams."""
        marks = self.marks.select_related('examination')
        if not marks.exists():
            return 0.0

        total_obtained = sum(m.marks_obtained for m in marks)
        total_possible = sum(m.examination.total_marks for m in marks)

        if total_possible == 0:
            return 0.0
        return round(float(total_obtained) / float(total_possible) * 100, 2)

    def get_gpa(self):
        """
        Calculate semester GPA based on weighted average.
        Grade points: A+=10, A=9, B+=8, B=7, C=6, D=5, F=0
        """
        grade_points = {
            'A+': 10, 'A': 9, 'B+': 8, 'B': 7,
            'C': 6, 'D': 5, 'F': 0
        }
        enrolled_subjects = self.subjects.all()
        if not enrolled_subjects.exists():
            return 0.0

        total_credit_points = 0.0
        total_credits = 0

        for subject in enrolled_subjects:
            marks_for_subject = self.marks.filter(
                examination__subject=subject
            )
            if marks_for_subject.exists():
                # Average grade for this subject
                avg_grade_point = 0.0
                count = 0
                for mark in marks_for_subject:
                    gp = grade_points.get(mark.grade, 0)
                    avg_grade_point += gp
                    count += 1
                if count > 0:
                    avg_grade_point /= count
                total_credit_points += avg_grade_point * subject.credits
                total_credits += subject.credits

        if total_credits == 0:
            return 0.0
        return round(total_credit_points / total_credits, 2)
