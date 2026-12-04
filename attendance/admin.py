"""
Admin configuration for AttendanceRecord model.
"""

from django.contrib import admin
from .models import AttendanceRecord


@admin.register(AttendanceRecord)
class AttendanceRecordAdmin(admin.ModelAdmin):
    list_display = ('student', 'subject', 'date', 'status', 'marked_by')
    list_filter = ('status', 'date', 'subject__department')
    search_fields = ('student__enrollment_number', 'student__user__first_name', 'subject__code')
    ordering = ('-date', 'subject')
