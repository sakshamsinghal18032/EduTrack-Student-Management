"""
Account views: login, logout, profile, and custom error handlers.
"""

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect

from .forms import LoginForm


def login_view(request):
    """
    GET: display login form.
    POST: authenticate user and redirect to dashboard based on role.
    """
    if request.user.is_authenticated:
        return redirect('dashboard:dashboard')

    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
                next_url = request.GET.get('next', '/dashboard/')
                return redirect(next_url)
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()

    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    """Log out the current user and redirect to login page."""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('accounts:login')


@login_required
def profile_view(request):
    """
    Display the current user's profile.
    Shows student or faculty specific information based on role.
    """
    context = {'user': request.user}

    if request.user.role == 'student':
        try:
            profile = request.user.student_profile
            context['profile'] = profile
            context['profile_type'] = 'student'
        except Exception:
            messages.warning(request, 'Student profile not found.')
    elif request.user.role == 'faculty':
        try:
            profile = request.user.faculty_profile
            context['profile'] = profile
            context['profile_type'] = 'faculty'
        except Exception:
            messages.warning(request, 'Faculty profile not found.')
    else:
        context['profile_type'] = 'admin'

    return render(request, 'accounts/profile.html', context)


def error_404(request, exception):
    """Custom 404 error handler."""
    return render(request, 'errors/404.html', status=404)


def error_403(request, exception):
    """Custom 403 error handler."""
    return render(request, 'errors/403.html', status=403)


def error_500(request):
    """Custom 500 error handler."""
    return render(request, 'errors/500.html', status=500)
