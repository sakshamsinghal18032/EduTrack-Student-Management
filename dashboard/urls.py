"""
URL patterns for the dashboard app.
"""

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_view, name='dashboard'),
    path('home/', views.dashboard_view, name='home'),
]
