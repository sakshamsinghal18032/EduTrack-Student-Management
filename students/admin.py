"""
Django admin configuration for StudentProfile.
"""

from django.contrib import admin
from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('enrollment_number', 'get_name', 'department', 'current_semester', 'phone', 'admission_date')
    list_filter = ('department', 'current_semester', 'gender')
    search_fields = ('enrollment_number', 'user__first_name', 'user__last_name', 'user__email', 'phone')
    ordering = ('enrollment_number',)

    def get_name(self, obj):
        return obj.get_full_name()
    get_name.short_description = 'Name'
