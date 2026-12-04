"""
Views for student management including full CRUD, search, filter,
individual performance report, and CSV export.
"""

import csv
import json
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse, Http404
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import admin_required, faculty_required
from .forms import StudentRegistrationForm, StudentUpdateForm
from .models import StudentProfile

User = get_user_model()


@login_required
def student_list(request):
    """
    List all students with search and department/semester filtering.
    Accessible to Admin and Faculty. Students redirected.
    """
    if request.user.role == 'student':
        messages.error(request, 'Access restricted to staff members.')
        return redirect('dashboard:dashboard')

    queryset = StudentProfile.objects.select_related('user').all()

    # Search query
    q = request.GET.get('q', '').strip()
    if q:
        queryset = queryset.filter(
            Q(enrollment_number__icontains=q) |
            Q(user__first_name__icontains=q) |
            Q(user__last_name__icontains=q) |
            Q(user__email__icontains=q)
        )

    # Department filter
    department = request.GET.get('department', '').strip()
    if department:
        queryset = queryset.filter(department=department)

    # Semester filter
    semester = request.GET.get('semester', '').strip()
    if semester:
        try:
            queryset = queryset.filter(current_semester=int(semester))
        except ValueError:
            pass

    # Order by enrollment number
    queryset = queryset.order_by('enrollment_number')

    # Pagination (15 per page)
    paginator = Paginator(queryset, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search_query': q,
        'selected_department': department,
        'selected_semester': semester,
        'departments': [c[0] for c in StudentProfile.DEPARTMENT_CHOICES],
        'semesters': list(range(1, 9)),
        'total_count': paginator.count,
    }
    return render(request, 'students/student_list.html', context)


@admin_required
def student_create(request):
    """
    Create a new student (User + StudentProfile) atomically.
    Admin only.
    """
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            try:
                with transaction.atomic():
                    user = User.objects.create_user(
                        username=form.cleaned_data['username'],
                        email=form.cleaned_data['email'],
                        password=form.cleaned_data['password'],
                        first_name=form.cleaned_data['first_name'],
                        last_name=form.cleaned_data['last_name'],
                        role='student'
                    )
                    profile = form.save(commit=False)
                    profile.user = user
                    profile.save()

                messages.success(request, f'Student {profile.get_full_name()} ({profile.enrollment_number}) created successfully!')
                return redirect('students:detail', pk=profile.pk)
            except Exception as e:
                messages.error(request, f'Error creating student: {str(e)}')
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = StudentRegistrationForm()

    return render(request, 'students/student_form.html', {
        'form': form,
        'title': 'Add New Student',
        'is_edit': False
    })


@login_required
def student_detail(request, pk):
    """
    View individual student details.
    Accessible to Admin, Faculty, or the student themselves.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)

    # Permission check
    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != student.pk:
            messages.error(request, 'You are only authorized to view your own profile.')
            return redirect('dashboard:dashboard')

    attendance_pct = student.get_attendance_percentage()
    overall_pct = student.get_overall_percentage()
    gpa = student.get_gpa()
    enrolled_subjects = student.subjects.select_related('faculty__user').all()
    recent_marks = student.marks.select_related('examination__subject').order_by('-examination__date')[:5]

    context = {
        'student': student,
        'attendance_percentage': attendance_pct,
        'overall_percentage': overall_pct,
        'gpa': gpa,
        'enrolled_subjects': enrolled_subjects,
        'recent_marks': recent_marks,
    }
    return render(request, 'students/student_detail.html', context)


@admin_required
def student_update(request, pk):
    """
    Update student and linked user profile.
    Admin only.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)

    if request.method == 'POST':
        form = StudentUpdateForm(request.POST, instance=student)
        if form.is_valid():
            try:
                with transaction.atomic():
                    # Update User fields
                    user = student.user
                    user.email = form.cleaned_data['email']
                    user.first_name = form.cleaned_data['first_name']
                    user.last_name = form.cleaned_data['last_name']
                    user.save()

                    # Update Profile
                    form.save()

                messages.success(request, f'Student {student.get_full_name()} updated successfully!')
                return redirect('students:detail', pk=student.pk)
            except Exception as e:
                messages.error(request, f'Error updating student: {str(e)}')
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = StudentUpdateForm(instance=student)

    return render(request, 'students/student_form.html', {
        'form': form,
        'student': student,
        'title': f'Edit Student: {student.enrollment_number}',
        'is_edit': True
    })


@admin_required
def student_delete(request, pk):
    """
    Delete student and linked user.
    Admin only.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)

    if request.method == 'POST':
        name = student.get_full_name()
        enrollment = student.enrollment_number
        try:
            with transaction.atomic():
                user = student.user
                student.delete()
                user.delete()
            messages.success(request, f'Student {name} ({enrollment}) has been deleted.')
            return redirect('students:list')
        except Exception as e:
            messages.error(request, f'Could not delete student: {str(e)}')
            return redirect('students:detail', pk=pk)

    return render(request, 'partials/_confirm_delete.html', {
        'object_name': f'Student: {student.get_full_name()} ({student.enrollment_number})',
        'cancel_url': f'/students/{pk}/',
        'warning_text': 'Deleting this student will also delete their attendance records, exam marks, and user account permanently.'
    })


@login_required
def student_report(request, pk):
    """
    Full individual performance report for a student.
    Contains subject attendance, marks, radar chart, grade distribution, and GPA.
    Accessible to Admin, Faculty, or the student themselves.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)

    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != student.pk:
            messages.error(request, 'You are only authorized to view your own performance report.')
            return redirect('dashboard:dashboard')

    # Subject-wise attendance calculation
    enrolled_subjects = student.subjects.all()
    subject_attendance = []
    radar_labels = []
    radar_data = []

    for subj in enrolled_subjects:
        records = student.attendance_records.filter(subject=subj)
        tot = records.count()
        pres = records.filter(status='Present').count()
        late = records.filter(status='Late').count()
        absent = records.filter(status='Absent').count()
        pct = round((pres + 0.5 * late) / tot * 100, 1) if tot > 0 else 0.0

        # Also get average mark in this subject
        subj_marks = student.marks.filter(examination__subject=subj)
        subj_avg = 0.0
        if subj_marks.exists():
            pcts = [m.percentage for m in subj_marks]
            subj_avg = round(sum(pcts) / len(pcts), 1)

        subject_attendance.append({
            'subject': subj,
            'total': tot,
            'present': pres,
            'late': late,
            'absent': absent,
            'percentage': pct,
            'marks_avg': subj_avg,
        })
        radar_labels.append(subj.code)
        radar_data.append(subj_avg)

    # All marks records
    all_marks = student.marks.select_related('examination__subject').order_by('examination__subject__code', '-examination__date')

    # Grade distribution
    grades_count = {'A+': 0, 'A': 0, 'B+': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
    for m in all_marks:
        if m.grade in grades_count:
            grades_count[m.grade] += 1

    overall_attendance = student.get_attendance_percentage()
    gpa = student.get_gpa()

    context = {
        'student': student,
        'subject_attendance': subject_attendance,
        'marks': all_marks,
        'overall_attendance': overall_attendance,
        'gpa': gpa,
        'grade_distribution': grades_count,
        'grade_labels_json': json.dumps(list(grades_count.keys())),
        'grade_data_json': json.dumps(list(grades_count.values())),
        'radar_labels_json': json.dumps(radar_labels),
        'radar_data_json': json.dumps(radar_data),
    }
    return render(request, 'students/student_report.html', context)


@admin_required
def export_students_csv(request):
    """
    Export students list to CSV.
    Admin only.
    """
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="edutrack_students.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Enrollment No', 'First Name', 'Last Name', 'Email',
        'Department', 'Semester', 'Phone', 'Gender',
        'Admission Date', 'Blood Group', 'Guardian Name', 'Guardian Phone',
        'Overall Attendance %', 'GPA'
    ])

    students = StudentProfile.objects.select_related('user').order_by('enrollment_number')
    for s in students:
        writer.writerow([
            s.enrollment_number,
            s.user.first_name,
            s.user.last_name,
            s.user.email,
            s.department,
            s.current_semester,
            s.phone,
            s.gender,
            s.admission_date.strftime('%Y-%m-%d') if s.admission_date else '',
            s.blood_group,
            s.guardian_name,
            s.guardian_phone,
            s.get_attendance_percentage(),
            s.get_gpa(),
        ])

    return response
