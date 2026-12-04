"""
Forms for the students app with regex and custom validations.
"""

import re
from datetime import date

from django import forms
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError

from .models import StudentProfile

User = get_user_model()


class StudentRegistrationForm(forms.ModelForm):
    """
    Form to register a new student user and create their StudentProfile.
    """
    # User account fields
    username = forms.CharField(
        max_length=150,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. rahul.kumar'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'e.g. rahul@example.com'})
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
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Temporary password'}),
        help_text='At least 8 characters'
    )

    class Meta:
        model = StudentProfile
        fields = [
            'enrollment_number', 'date_of_birth', 'gender', 'phone',
            'department', 'current_semester', 'admission_date',
            'blood_group', 'guardian_name', 'guardian_phone', 'address'
        ]
        widgets = {
            'enrollment_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. CS20230001'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+919876543210'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'current_semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'admission_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'guardian_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Guardian full name'}),
            'guardian_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+919876543211'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Residential address'}),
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

    def clean_enrollment_number(self):
        enrollment_number = self.cleaned_data.get('enrollment_number', '').strip().upper()
        if not re.match(r'^[A-Z]{2,4}\d{4,10}$', enrollment_number):
            raise ValidationError(
                'Enrollment number must be 2-4 uppercase letters followed by 4-10 digits. '
                'Example: CS20230001'
            )
        if StudentProfile.objects.filter(enrollment_number=enrollment_number).exists():
            raise ValidationError('A student with this enrollment number already exists.')
        return enrollment_number

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        if not re.match(r'^\+?\d{10,15}$', phone):
            raise ValidationError('Phone number must be 10-15 digits, optionally prefixed with +.')
        return phone

    def clean_guardian_phone(self):
        guardian_phone = self.cleaned_data.get('guardian_phone', '').strip()
        if not re.match(r'^\+?\d{10,15}$', guardian_phone):
            raise ValidationError('Guardian phone must be 10-15 digits, optionally prefixed with +.')
        return guardian_phone

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            today = date.today()
            if dob >= today:
                raise ValidationError('Date of birth must be in the past.')
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 15:
                raise ValidationError('Student must be at least 15 years old.')
        return dob

    def clean_admission_date(self):
        adm_date = self.cleaned_data.get('admission_date')
        if adm_date and adm_date > date.today():
            raise ValidationError('Admission date cannot be in the future.')
        return adm_date


class StudentUpdateForm(forms.ModelForm):
    """
    Form to update existing student details and user info.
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
        model = StudentProfile
        fields = [
            'date_of_birth', 'gender', 'phone',
            'department', 'current_semester', 'admission_date',
            'blood_group', 'guardian_name', 'guardian_phone', 'address'
        ]
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'current_semester': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 8}),
            'admission_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'blood_group': forms.Select(attrs={'class': 'form-select'}),
            'guardian_name': forms.TextInput(attrs={'class': 'form-control'}),
            'guardian_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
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

    def clean_guardian_phone(self):
        guardian_phone = self.cleaned_data.get('guardian_phone', '').strip()
        if not re.match(r'^\+?\d{10,15}$', guardian_phone):
            raise ValidationError('Guardian phone must be 10-15 digits, optionally prefixed with +.')
        return guardian_phone
