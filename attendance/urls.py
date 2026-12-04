"""
URL patterns for the attendance app.
"""

from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('mark/', views.mark_attendance, name='mark'),
    path('report/', views.attendance_report, name='report'),
    path('my/', views.student_attendance, name='my_attendance'),
    path('student/<int:student_id>/', views.student_attendance, name='student_attendance'),
    path('export/csv/', views.export_attendance_csv, name='export_csv'),
]
