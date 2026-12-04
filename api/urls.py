"""
URL patterns for EduTrack JSON API endpoints.
"""

from django.urls import path
from . import views

app_name = 'api'

urlpatterns = [
    path('students/', views.api_students, name='students'),
    path('students/<int:pk>/', views.api_student_detail, name='student_detail'),
    path('faculty/', views.api_faculty, name='faculty'),
    path('subjects/', views.api_subjects, name='subjects'),
    path('attendance/<int:student_id>/', views.api_attendance, name='attendance'),
    path('marks/<int:student_id>/', views.api_marks, name='marks'),
    path('dashboard/stats/', views.api_dashboard_stats, name='dashboard_stats'),
]
