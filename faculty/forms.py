"""
Forms for faculty management with employee ID regex and custom validation.
"""

import re
from datetime import date

from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from .models import FacultyProfile

User = get_user_model()


class FacultyRegistrationForm(forms.ModelForm):
    """
    Form to register a new faculty member with User account and FacultyProfile.
    """
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. prof.sharma'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g. sharma@edutrack.edu'})
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'})
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Initial password'}),
        help_text='At least 6 characters'
    )

    class Meta:
        model = FacultyProfile
        fields = [
            'employee_id', 'department', 'designation', 'phone',
            'specialization', 'date_of_joining', 'qualification'
        ]
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. FAC20230001'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'designation': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+919876543220'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Machine Learning, Cloud Systems'}),
            'date_of_joining': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Ph.D. in Computer Engineering'}),
        }

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('A user with this username already exists.')
        return username

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('A user with this email address already exists.')
        return email

    def clean_password(self):
        password = self.cleaned_data.get('password')
        if len(password) < 6:
            raise ValidationError('Password must be at least 6 characters long.')
        return password

    def clean_employee_id(self):
        emp_id = self.cleaned_data.get('employee_id', '').strip().upper()
        if not re.match(r'^FAC\d{4,10}$', emp_id):
            raise ValidationError(
                'Employee ID must start with "FAC" followed by 4-10 digits. '
                'Example: FAC20230001'
            )
        if FacultyProfile.objects.filter(employee_id=emp_id).exists():
            raise ValidationError('A faculty member with this Employee ID already exists.')
        return emp_id

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.match(r'^\+?\d{10,15}$', phone):
            raise ValidationError('Phone number must be 10-15 digits, optionally prefixed with +.')
        return phone

    def clean_date_of_joining(self):
        doj = self.cleaned_data.get('date_of_joining')
        if doj and doj > date.today():
            raise ValidationError('Date of joining cannot be in the future.')
        return doj


class FacultyUpdateForm(forms.ModelForm):
    """
    Form to update existing faculty details.
    """
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )
    first_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=50,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = FacultyProfile
        fields = [
            'department', 'designation', 'phone',
            'specialization', 'date_of_joining', 'qualification'
        ]
        widgets = {
            'department': forms.Select(attrs={'class': 'form-select'}),
            'designation': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'specialization': forms.TextInput(attrs={'class': 'form-control'}),
            'date_of_joining': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'qualification': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.user:
            self.fields['email'].initial = self.instance.user.email
            self.fields['first_name'].initial = self.instance.user.first_name
            self.fields['last_name'].initial = self.instance.user.last_name

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exclude(pk=self.instance.user.pk).exists():
            raise ValidationError('A user with this email address already exists.')
        return email

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.match(r'^\+?\d{10,15}$', phone):
            raise ValidationError('Phone number must be 10-15 digits, optionally prefixed with +.')
        return phone
