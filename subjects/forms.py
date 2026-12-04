"""
Forms for subject management with code regex and relationship handling.
"""

import re
from django import forms
from django.core.exceptions import ValidationError

from faculty.models import FacultyProfile
from students.models import StudentProfile
from .models import Subject


class SubjectForm(forms.ModelForm):
    """
    Form to create or update a subject with assigned faculty and enrolled students.
    """
    faculty = forms.ModelChoiceField(
        queryset=FacultyProfile.objects.select_related('user').all(),
        required=False,
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='-- Select Faculty (Optional) --'
    )
    students = forms.ModelMultipleChoiceField(
        queryset=StudentProfile.objects.select_related('user').all(),
        required=False,
        widget=forms.SelectMultiple(attrs={'class': 'form-select', 'size': '8'}),
        help_text='Hold Cmd (Mac) or Ctrl (Windows) to select multiple students'
    )

    class Meta:
        model = Subject
        fields = ['code', 'name', 'credits', 'semester', 'department', 'faculty', 'students']
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CS201'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Data Structures & Algorithms'}),
            'credits': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 6}),
            'semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'department': forms.Select(attrs={'class': 'form-select'}),
        }

    def clean_code(self):
        code = self.cleaned_data.get('code', '').strip().upper()
        if not re.match(r'^[A-Z]{2,4}\d{3,4}$', code):
            raise ValidationError(
                'Subject code must be 2-4 uppercase letters followed by 3-4 digits. '
                'Example: CS201, ECE302'
            )
        qs = Subject.objects.filter(code=code)
        if self.instance and self.instance.pk:
            qs = qs.exclude(pk=self.instance.pk)
        if qs.exists():
            raise ValidationError('A subject with this code already exists.')
        return code

    def clean_credits(self):
        credits = self.cleaned_data.get('credits')
        if credits is not None and (credits < 1 or credits > 6):
            raise ValidationError('Credits must be between 1 and 6.')
        return credits

    def clean_semester(self):
        semester = self.cleaned_data.get('semester')
        if semester is not None and (semester < 1 or semester > 8):
            raise ValidationError('Semester must be between 1 and 8.')
        return semester
