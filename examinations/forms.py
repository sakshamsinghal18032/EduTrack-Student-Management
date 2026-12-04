"""
Forms for examination creation and marks entry.
"""

from datetime import date
from django import forms
from django.core.exceptions import ValidationError

from subjects.models import Subject
from .models import Examination, Mark


class ExaminationForm(forms.ModelForm):
    """
    Form to create or edit an examination.
    """
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='-- Select Subject --'
    )

    class Meta:
        model = Examination
        fields = ['name', 'exam_type', 'subject', 'date', 'total_marks', 'passing_marks']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Midterm Examination 1'}),
            'exam_type': forms.Select(attrs={'class': 'form-select'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'total_marks': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'e.g. 100'}),
            'passing_marks': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'e.g. 40'}),
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.role == 'faculty' and hasattr(user, 'faculty_profile'):
            self.fields['subject'].queryset = Subject.objects.filter(faculty=user.faculty_profile)

    def clean(self):
        cleaned_data = super().clean()
        total_marks = cleaned_data.get('total_marks')
        passing_marks = cleaned_data.get('passing_marks')

        if total_marks and passing_marks:
            if passing_marks > total_marks:
                raise ValidationError({
                    'passing_marks': 'Passing marks cannot exceed total marks.'
                })
        return cleaned_data


class MarkForm(forms.ModelForm):
    """
    Form for entering or editing an individual student's mark.
    """
    class Meta:
        model = Mark
        fields = ['marks_obtained', 'remarks']
        widgets = {
            'marks_obtained': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.5', 'min': 0}),
            'remarks': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Optional feedback'}),
        }
