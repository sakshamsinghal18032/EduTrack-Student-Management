"""
Custom role-based access decorators for EduTrack.
Provides admin_required, faculty_required, and student_required decorators
that stack on @login_required and use django.contrib.messages for feedback.
"""

from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect


def admin_required(view_func):
    """
    Decorator: only users with role='admin' can access.
    Others are redirected to dashboard with an error message.
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role != 'admin':
            messages.error(request, 'Access denied. Admin privileges required.')
            return redirect('dashboard:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def faculty_required(view_func):
    """
    Decorator: admin + faculty can access.
    Students are redirected to dashboard with an error message.
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role not in ('admin', 'faculty'):
            messages.error(request, 'Access denied. Faculty privileges required.')
            return redirect('dashboard:dashboard')
        return view_func(request, *args, **kwargs)
    return wrapper


def student_required(view_func):
    """
    Decorator: admin + the specific student can access.
    Faculty and other students are redirected to dashboard with an error message.
    The view must accept a 'pk' kwarg identifying the student profile.
    """
    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        if request.user.role == 'admin':
            return view_func(request, *args, **kwargs)
        if request.user.role == 'student':
            # Check if the student is accessing their own data
            pk = kwargs.get('pk')
            if pk is not None:
                try:
                    if request.user.student_profile.pk == int(pk):
                        return view_func(request, *args, **kwargs)
                except Exception:
                    pass
            else:
                # No pk means accessing own data
                return view_func(request, *args, **kwargs)
        messages.error(request, 'Access denied. You can only view your own data.')
        return redirect('dashboard:dashboard')
    return wrapper
