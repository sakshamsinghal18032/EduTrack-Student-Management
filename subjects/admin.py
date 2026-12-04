"""
Admin configuration for Subject model.
"""

from django.contrib import admin
from .models import Subject


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'department', 'semester', 'credits', 'faculty')
    list_filter = ('department', 'semester', 'credits')
    search_fields = ('code', 'name', 'faculty__user__first_name', 'faculty__user__last_name')
    filter_horizontal = ('students',)
    ordering = ('code',)
