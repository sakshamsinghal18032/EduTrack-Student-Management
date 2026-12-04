"""
Attendance Record model for tracking daily student attendance
per subject with Present/Absent/Late status.
"""

from datetime import date

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models


class AttendanceRecord(models.Model):
    """
    Daily attendance record for a student in a specific subject.
    Unique constraint: one record per student per subject per date.
    """
    STATUS_CHOICES = (
        ('Present', 'Present'),
        ('Absent', 'Absent'),
        ('Late', 'Late'),
    )

    student = models.ForeignKey(
        'students.StudentProfile',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    subject = models.ForeignKey(
        'subjects.Subject',
        on_delete=models.CASCADE,
        related_name='attendance_records'
    )
    date = models.DateField()
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Present')
    marked_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='marked_attendance'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', 'student']
        unique_together = ['student', 'subject', 'date']
        verbose_name = 'Attendance Record'
        verbose_name_plural = 'Attendance Records'

    def __str__(self):
        return f"{self.student.enrollment_number} - {self.subject.code} - {self.date} - {self.status}"

    def clean(self):
        """Model-level validation."""
        super().clean()
        # Cannot mark attendance for future dates
        if self.date and self.date > date.today():
            raise ValidationError({
                'date': 'Cannot mark attendance for future dates.'
            })
        # Student must be enrolled in the subject
        if self.student_id and self.subject_id:
            if not self.subject.students.filter(pk=self.student.pk).exists():
                raise ValidationError(
                    'Student is not enrolled in this subject.'
                )
