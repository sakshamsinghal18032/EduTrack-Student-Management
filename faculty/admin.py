"""
Admin configuration for FacultyProfile.
"""

from django.contrib import admin
from .models import FacultyProfile


@admin.register(FacultyProfile)
class FacultyProfileAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'get_name', 'department', 'designation', 'phone', 'specialization')
    list_filter = ('department', 'designation')
    search_fields = ('employee_id', 'user__first_name', 'user__last_name', 'user__email', 'specialization')
    ordering = ('employee_id',)

    def get_name(self, obj):
        return obj.get_full_name()
    get_name.short_description = 'Name'
