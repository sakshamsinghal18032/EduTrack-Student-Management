"""
Views for subject management: list, create, detail, update, delete.
"""

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q, Count
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import admin_required
from .forms import SubjectForm
from .models import Subject


@login_required
def subject_list(request):
    """
    List all subjects with department and semester filters.
    Accessible to all logged-in roles.
    """
    queryset = Subject.objects.select_related('faculty__user').annotate(
        enrolled_count=Count('students')
    )

    # If student, highlight enrolled or filter
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(code__icontains=q) |
            Q(name__icontains=q) |
            Q(faculty__user__first_name__icontains=q) |
            Q(faculty__user__last_name__icontains=q)
        )

    department = request.GET.get('department', '').strip()
    if department:
        queryset = queryset.filter(department=department)

    semester = request.GET.get('semester', '').strip()
    if semester:
        try:
            queryset = queryset.filter(semester=int(semester))
        except ValueError:
            pass

    queryset = queryset.order_by('code')

    paginator = Paginator(queryset, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # If user is student, identify their enrolled subject IDs for UI badges
    enrolled_ids = set()
    if request.user.role == 'student' and hasattr(request.user, 'student_profile'):
        enrolled_ids = set(request.user.student_profile.subjects.values_list('id', flat=True))

    context = {
        'page_obj': page_obj,
        'search_query': q,
        'selected_department': department,
        'selected_semester': semester,
        'departments': [c[0] for c in Subject.DEPARTMENT_CHOICES],
        'semesters': list(range(1, 9)),
        'total_count': paginator.count,
        'enrolled_ids': enrolled_ids,
    }
    return render(request, 'subjects/subject_list.html', context)


@admin_required
def subject_create(request):
    """
    Create a new subject. Admin only.
    """
    if request.method == 'POST':
        form = SubjectForm(request.POST)
        if form.is_valid():
            subject = form.save()
            messages.success(request, f'Subject {subject.code} - {subject.name} created successfully!')
            return redirect('subjects:detail', pk=subject.pk)
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = SubjectForm()

    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'title': 'Add New Subject',
        'is_edit': False
    })


@login_required
def subject_detail(request, pk):
    """
    View subject details, enrolled students, examinations, and assigned faculty.
    """
    subject = get_object_or_404(
        Subject.objects.select_related('faculty__user'),
        pk=pk
    )

    enrolled_students = subject.students.select_related('user').order_by('enrollment_number')
    examinations = subject.examinations.all().order_by('-date')
    class_average = subject.get_class_average()

    context = {
        'subject': subject,
        'enrolled_students': enrolled_students,
        'examinations': examinations,
        'class_average': class_average,
        'enrolled_count': enrolled_students.count(),
    }
    return render(request, 'subjects/subject_detail.html', context)


@admin_required
def subject_update(request, pk):
    """
    Update subject information and enrollments. Admin only.
    """
    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        form = SubjectForm(request.POST, instance=subject)
        if form.is_valid():
            form.save()
            messages.success(request, f'Subject {subject.code} updated successfully!')
            return redirect('subjects:detail', pk=subject.pk)
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = SubjectForm(instance=subject)

    return render(request, 'subjects/subject_form.html', {
        'form': form,
        'subject': subject,
        'title': f'Edit Subject: {subject.code}',
        'is_edit': True
    })


@admin_required
def subject_delete(request, pk):
    """
    Delete subject. Admin only.
    """
    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        code = subject.code
        name = subject.name
        try:
            subject.delete()
            messages.success(request, f'Subject {code} ({name}) has been deleted.')
            return redirect('subjects:list')
        except Exception as e:
            messages.error(request, f'Could not delete subject: {str(e)}')
            return redirect('subjects:detail', pk=pk)

    return render(request, 'partials/_confirm_delete.html', {
        'object_name': f'Subject: {subject.code} - {subject.name}',
        'cancel_url': f'/subjects/{pk}/',
        'warning_text': 'Deleting this subject will remove related attendance records and examinations.'
    })
