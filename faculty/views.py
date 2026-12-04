"""
Views for faculty management: list, create, detail, update, delete.
"""

from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q, Count
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import admin_required
from .forms import FacultyRegistrationForm, FacultyUpdateForm
from .models import FacultyProfile

User = get_user_model()


@admin_required
def faculty_list(request):
    """
    List all faculty members with search and department filtering.
    Admin only.
    """
    queryset = FacultyProfile.objects.select_related('user').annotate(
        assigned_subjects_count=Count('subjects')
    )

    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(employee_id__icontains=q) |
            Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q) |
            Q(user__email__icontains=q) |
            Q(specialization__icontains=q)
        )

    department = request.GET.get('department', '').strip()
    if department:
        queryset = queryset.filter(department=department)

    queryset = queryset.order_by('employee_id')

    paginator = Paginator(queryset, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search_query': q,
        'selected_department': department,
        'departments': [c[0] for c in FacultyProfile.DEPARTMENT_CHOICES],
        'total_count': paginator.count,
    }
    return render(request, 'faculty/faculty_list.html', context)


@admin_required
def faculty_create(request):
    """
    Create a new faculty member with User (role='faculty') and FacultyProfile.
    Admin only.
    """
    if request.method == 'POST':
        form = FacultyRegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                        role='faculty'
                    )
                    profile = form.save(commit=False)
                    profile.user = user
                    profile.save()

                messages.success(request, f'Faculty member {profile.get_full_name()} ({profile.employee_id}) created successfully!')
                return redirect('faculty:detail', pk=profile.pk)
            except Exception as e:
                messages.error(request, f'Error creating faculty: {str(e)}')
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = FacultyRegistrationForm()

    return render(request, 'faculty/faculty_form.html', {
        'form': form,
        'title': 'Add Faculty Member',
        'is_edit': False
    })


@login_required
def faculty_detail(request, pk):
    """
    View faculty profile details, assigned subjects, and student count.
    Accessible to Admin or the faculty member themselves.
    """
    faculty = get_object_or_404(FacultyProfile.objects.select_related('user'), pk=pk)

    if request.user.role == 'student':
        messages.error(request, 'Access restricted.')
        return redirect('dashboard:dashboard')

    if request.user.role == 'faculty' and (not hasattr(request.user, 'faculty_profile') or request.user.faculty_profile.pk != faculty.pk):
        messages.error(request, 'You can only view your own profile.')
        return redirect('dashboard:dashboard')

    subjects = faculty.subjects.annotate(student_count=Count('students')).all()
    total_students = faculty.get_student_count()

    context = {
        'faculty': faculty,
        'subjects': subjects,
        'total_students': total_students,
    }
    return render(request, 'faculty/faculty_detail.html', context)


@admin_required
def faculty_update(request, pk):
    """
    Update faculty details. Admin only.
    """
    faculty = get_object_or_404(FacultyProfile.objects.select_related('user'), pk=pk)

    if request.method == 'POST':
        form = FacultyUpdateForm(request.POST, instance=faculty)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = faculty.user
                    user.email = form.cleaned_data['email']
                    user.first_name = form.cleaned_data['first_name']
                    user.last_name = form.cleaned_data['last_name']
                    user.save()

                    form.save()

                messages.success(request, f'Faculty {faculty.get_full_name()} updated successfully!')
                return redirect('faculty:detail', pk=faculty.pk)
            except Exception as e:
                messages.error(request, f'Error updating faculty: {str(e)}')
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = FacultyUpdateForm(instance=faculty)

    return render(request, 'faculty/faculty_form.html', {
        'form': form,
        'faculty': faculty,
        'title': f'Edit Faculty: {faculty.employee_id}',
        'is_edit': True
    })


@admin_required
def faculty_delete(request, pk):
    """
    Delete faculty and linked user. Admin only.
    """
    faculty = get_object_or_404(FacultyProfile.objects.select_related('user'), pk=pk)

    if request.method == 'POST':
        name = faculty.get_full_name()
        emp_id = faculty.employee_id
        try:
            with transaction.atomic():
                user = faculty.user
                faculty.delete()
                user.delete()
            messages.success(request, f'Faculty member {name} ({emp_id}) deleted.')
            return redirect('faculty:list')
        except Exception as e:
            messages.error(request, f'Could not delete faculty: {str(e)}')
            return redirect('faculty:detail', pk=pk)

    return render(request, 'partials/_confirm_delete.html', {
        'object_name': f'Faculty: {faculty.get_full_name()} ({faculty.employee_id})',
        'cancel_url': f'/faculty/{pk}/',
        'warning_text': 'Deleting this faculty member will unassign them from their subjects and delete their user account.'
    })
