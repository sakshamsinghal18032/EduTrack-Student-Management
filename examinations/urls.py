"""
URL patterns for the examinations app.
"""

from django.urls import path
from . import views

app_name = 'examinations'

urlpatterns = [
    path('', views.exam_list, name='list'),
    path('create/', views.exam_create, name='create'),
    path('<int:pk>/results/', views.exam_results, name='results'),
    path('<int:pk>/marks/', views.marks_entry, name='marks_entry'),
    path('export/csv/', views.export_marks_csv, name='export_csv'),
]
