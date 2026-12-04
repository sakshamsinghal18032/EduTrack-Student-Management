"""
Examination and Mark models for managing exams, marks entry,
auto-grading, and result tracking.
"""

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Examination(models.Model):
    """
    Examination/assessment linked to a subject.
    Supports midterms, finals, quizzes, and assignments.
    """
    EXAM_TYPE_CHOICES = (
        ('Midterm', 'Midterm'),
        ('Final', 'Final'),
        ('Quiz', 'Quiz'),
        ('Assignment', 'Assignment'),
    )

    name = models.CharField(max_length=100)
    exam_type = models.CharField(max_length=20, choices=EXAM_TYPE_CHOICES)
    subject = models.ForeignKey(
        'subjects.Subject',
        on_delete=models.CASCADE,
        related_name='examinations'
    )
    date = models.DateField()
    total_marks = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    passing_marks = models.PositiveIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date']
        unique_together = ['name', 'subject']
        verbose_name = 'Examination'
        verbose_name_plural = 'Examinations'

    def __str__(self):
        return f"{self.name} - {self.subject.code} ({self.exam_type})"

    def clean(self):
        """Model-level validation."""
        super().clean()
        if self.passing_marks and self.total_marks:
            if self.passing_marks > self.total_marks:
                raise ValidationError({
                    'passing_marks': 'Passing marks cannot exceed total marks.'
                })


class Mark(models.Model):
    """
    Individual mark entry for a student in an examination.
    Grade is auto-calculated on save.
    """
    student = models.ForeignKey(
        'students.StudentProfile',
        on_delete=models.CASCADE,
        related_name='marks'
    )
    examination = models.ForeignKey(
        Examination,
        on_delete=models.CASCADE,
        related_name='marks'
    )
    marks_obtained = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    grade = models.CharField(max_length=5, blank=True)
    remarks = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-examination__date', 'student']
        unique_together = ['student', 'examination']
        verbose_name = 'Mark'
        verbose_name_plural = 'Marks'

    def __str__(self):
        return (f"{self.student.enrollment_number} - {self.examination.name}: "
                f"{self.marks_obtained}/{self.examination.total_marks} ({self.grade})")

    def clean(self):
        """Model-level validation."""
        super().clean()
        if self.marks_obtained is not None and self.examination_id:
            if self.marks_obtained > self.examination.total_marks:
                raise ValidationError({
                    'marks_obtained': f'Marks obtained cannot exceed total marks '
                                      f'({self.examination.total_marks}).'
                })
            if self.marks_obtained < 0:
                raise ValidationError({
                    'marks_obtained': 'Marks obtained cannot be negative.'
                })
        # Student must be enrolled in the exam's subject
        if self.student_id and self.examination_id:
            if not self.examination.subject.students.filter(pk=self.student.pk).exists():
                raise ValidationError(
                    'Student is not enrolled in this subject.'
                )

    def save(self, *args, **kwargs):
        """Auto-calculate grade before saving."""
        if self.marks_obtained is not None and self.examination_id:
            percentage = (float(self.marks_obtained) / float(self.examination.total_marks)) * 100
            if percentage >= 90:
                self.grade = 'A+'
            elif percentage >= 80:
                self.grade = 'A'
            elif percentage >= 70:
                self.grade = 'B+'
            elif percentage >= 60:
                self.grade = 'B'
            elif percentage >= 50:
                self.grade = 'C'
            elif percentage >= 40:
                self.grade = 'D'
            else:
                self.grade = 'F'
        super().save(*args, **kwargs)

    @property
    def percentage(self):
        """Calculate percentage for this mark."""
        if self.examination.total_marks == 0:
            return 0.0
        return round(float(self.marks_obtained) / float(self.examination.total_marks) * 100, 2)

    @property
    def is_pass(self):
        """Check if student passed this examination."""
        return self.marks_obtained >= self.examination.passing_marks
