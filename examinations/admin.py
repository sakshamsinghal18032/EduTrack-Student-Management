"""
Admin configuration for Examination and Mark models.
"""

from django.contrib import admin
from .models import Examination, Mark


@admin.register(Examination)
class ExaminationAdmin(admin.ModelAdmin):
    list_display = ('name', 'exam_type', 'subject', 'date', 'total_marks', 'passing_marks')
    list_filter = ('exam_type', 'subject__department')
    search_fields = ('name', 'subject__code', 'subject__name')
    ordering = ('-date',)


@admin.register(Mark)
class MarkAdmin(admin.ModelAdmin):
    list_display = ('student', 'examination', 'marks_obtained', 'grade')
    list_filter = ('grade', 'examination__subject')
    search_fields = ('student__enrollment_number', 'examination__name')
    ordering = ('-examination__date',)
