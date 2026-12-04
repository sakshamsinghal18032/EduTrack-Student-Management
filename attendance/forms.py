"""
Forms for attendance tracking and reporting.
"""

from datetime import date
from django import forms
from django.core.exceptions import ValidationError

from subjects.models import Subject


class AttendanceFilterForm(forms.Form):
    """
    Form to select a subject and date for attendance marking.
    """
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        widget=forms.Select(attrs={'class': 'form-select'}),
        empty_label='-- Select Subject --'
    )
    date = forms.DateField(
        initial=date.today,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'max': date.today().isoformat()
        })
    )

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user and user.role == 'faculty' and hasattr(user, 'faculty_profile'):
            self.fields['subject'].queryset = Subject.objects.filter(faculty=user.faculty_profile)

    def clean_date(self):
        d = self.cleaned_data.get('date')
        if d and d > date.today():
            raise ValidationError('Attendance cannot be recorded for future dates.')
        return d
