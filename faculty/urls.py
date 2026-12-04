"""
URL patterns for the faculty app.
"""

from django.urls import path
from . import views

app_name = 'faculty'

urlpatterns = [
    path('', views.faculty_list, name='list'),
    path('create/', views.faculty_create, name='create'),
    path('<int:pk>/', views.faculty_detail, name='detail'),
    path('<int:pk>/edit/', views.faculty_update, name='update'),
    path('<int:pk>/delete/', views.faculty_delete, name='delete'),
]
