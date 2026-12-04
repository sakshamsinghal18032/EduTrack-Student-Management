"""
Root URL configuration for EduTrack.
"""

from django.contrib import admin
from django.shortcuts import redirect
from django.urls import path, include
from django.views.generic.base import RedirectView

def root_redirect(request):
    """Redirect root / to dashboard or login."""
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')
    return redirect('accounts:login')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('favicon.ico', RedirectView.as_view(url='/static/images/favicon.svg', permanent=True)),
    path('', root_redirect, name='root'),
    path('accounts/', include('accounts.urls')),
    path('dashboard/', include('dashboard.urls')),
    path('students/', include('students.urls')),
    path('faculty/', include('faculty.urls')),
    path('subjects/', include('subjects.urls')),
    path('attendance/', include('attendance.urls')),
    path('examinations/', include('examinations.urls')),
    path('api/', include('api.urls')),
]

handler404 = 'accounts.views.error_404'
handler403 = 'accounts.views.error_403'
handler500 = 'accounts.views.error_500'
