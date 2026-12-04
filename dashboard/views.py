"""
Role-based dashboards with live database statistics and analytics.
All metrics are dynamically calculated via Django ORM aggregations.
"""

import json
from datetime import date, timedelta
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, F, Q
from django.shortcuts import render, redirect

from accounts.models import CustomUser
from attendance.models import AttendanceRecord
from examinations.models import Examination, Mark
from faculty.models import FacultyProfile
from students.models import StudentProfile
from subjects.models import Subject


@login_required
def dashboard_view(request):
    """
    Main dashboard router view. Renders role-specific dashboard with live DB statistics.
    """
    role = request.user.role

    if role == 'admin':
        return admin_dashboard(request)
    elif role == 'faculty':
        return faculty_dashboard(request)
    elif role == 'student':
        return student_dashboard(request)
    else:
        # Fallback to admin or profile
        return redirect('accounts:profile')


def admin_dashboard(request):
    """
    Analytics and system overview for Administrators.
    All data queried from database.
    """
    total_students = StudentProfile.objects.count()
    total_faculty = FacultyProfile.objects.count()
    total_subjects = Subject.objects.count()
    active_students = StudentProfile.objects.filter(user__is_active=True).count()

    # 1. Department Distribution (for Bar Chart)
    dept_qs = StudentProfile.objects.values('department').annotate(
        count=Count('id')
    ).order_by('department')

    dept_labels = [item['department'] for item in dept_qs]
    dept_counts = [item['count'] for item in dept_qs]

    # 2. Attendance Trend over last 14 days (for Line Chart)
    fourteen_days_ago = date.today() - timedelta(days=14)
    daily_records = AttendanceRecord.objects.filter(
        date__gte=fourteen_days_ago
    ).values('date').annotate(
        total=Count('id'),
        present=Count('id', filter=Q(status='Present')),
        late=Count('id', filter=Q(status='Late'))
    ).order_by('date')

    trend_labels = []
    trend_data = []
    for day in daily_records:
        trend_labels.append(day['date'].strftime('%d %b'))
        tot = day['total']
        pct = round((day['present'] + 0.5 * day['late']) / tot * 100, 1) if tot > 0 else 0.0
        trend_data.append(pct)

    # 3. Overall Pass / Fail Ratio (for Doughnut Chart)
    all_marks = Mark.objects.select_related('examination').all()
    pass_count = sum(1 for m in all_marks if m.is_pass)
    fail_count = len(all_marks) - pass_count

    # 4. Top 5 Performing Students
    all_students = StudentProfile.objects.select_related('user').all()
    student_scores = []
    for s in all_students:
        pct = s.get_overall_percentage()
        if pct > 0:
            student_scores.append({
                'student': s,
                'overall_pct': pct,
                'gpa': s.get_gpa(),
                'attendance': s.get_attendance_percentage(),
            })
    student_scores.sort(key=lambda x: x['overall_pct'], reverse=True)
    top_performers = student_scores[:5]

    # 5. Recent Activity
    recent_attendance = AttendanceRecord.objects.select_related('student__user', 'subject').order_by('-created_at')[:5]
    recent_marks = Mark.objects.select_related('student__user', 'examination').order_by('-created_at')[:5]

    context = {
        'total_students': total_students,
        'total_faculty': total_faculty,
        'total_subjects': total_subjects,
        'active_students': active_students,
        'dept_labels_json': json.dumps(dept_labels),
        'dept_data_json': json.dumps(dept_counts),
        'trend_labels_json': json.dumps(trend_labels),
        'trend_data_json': json.dumps(trend_data),
        'pass_count': pass_count,
        'fail_count': fail_count,
        'top_performers': top_performers,
        'recent_attendance': recent_attendance,
        'recent_marks': recent_marks,
    }
    return render(request, 'dashboard/admin_dashboard.html', context)


def faculty_dashboard(request):
    """
    Dashboard for faculty members: assigned subjects, class averages, today's attendance, upcoming exams.
    """
    if not hasattr(request.user, 'faculty_profile'):
        messages.warning(request, 'Faculty profile not configured.')
        return redirect('accounts:profile')

    faculty = request.user.faculty_profile
    my_subjects = faculty.subjects.annotate(student_count=Count('students')).all()
    total_students = faculty.get_student_count()

    # Today's attendance summary for faculty's subjects
    today = date.today()
    today_records = AttendanceRecord.objects.filter(
        subject__faculty=faculty,
        date=today
    )
    today_present = today_records.filter(status='Present').count()
    today_late = today_records.filter(status='Late').count()
    today_absent = today_records.filter(status='Absent').count()
    today_total = today_records.count()
    today_pct = round((today_present + 0.5 * today_late) / today_total * 100, 1) if today_total > 0 else 0.0

    # Class average per subject (for Bar Chart)
    subject_names = []
    subject_averages = []
    for s in my_subjects:
        subject_names.append(s.code)
        subject_averages.append(float(s.get_class_average()))

    # Upcoming examinations
    upcoming_exams = Examination.objects.filter(
        subject__faculty=faculty,
        date__gte=today
    ).order_by('date')[:5]

    context = {
        'faculty': faculty,
        'my_subjects': my_subjects,
        'total_students': total_students,
        'today_total': today_total,
        'today_present': today_present,
        'today_late': today_late,
        'today_absent': today_absent,
        'today_pct': today_pct,
        'upcoming_exams': upcoming_exams,
        'subject_names_json': json.dumps(subject_names),
        'subject_averages_json': json.dumps(subject_averages),
    }
    return render(request, 'dashboard/faculty_dashboard.html', context)


def student_dashboard(request):
    """
    Dashboard for students: overall attendance, GPA, subject breakdown, radar chart, recent marks.
    """
    if not hasattr(request.user, 'student_profile'):
        messages.warning(request, 'Student profile not configured.')
        return redirect('accounts:profile')

    student = request.user.student_profile
    overall_attendance = student.get_attendance_percentage()
    gpa = student.get_gpa()
    overall_percentage = student.get_overall_percentage()

    # Enrolled subjects and per-subject attendance
    enrolled_subjects = student.subjects.select_related('faculty__user').all()
    subject_attendance_list = []
    radar_labels = []
    radar_data = []

    for subj in enrolled_subjects:
        records = student.attendance_records.filter(subject=subj)
        tot = records.count()
        pres = records.filter(status='Present').count()
        late = records.filter(status='Late').count()
        absent = records.filter(status='Absent').count()
        pct = round((pres + 0.5 * late) / tot * 100, 1) if tot > 0 else 0.0

        # Mark average
        subj_marks = student.marks.filter(examination__subject=subj)
        mark_avg = 0.0
        if subj_marks.exists():
            pcts = [m.percentage for m in subj_marks]
            mark_avg = round(sum(pcts) / len(pcts), 1)

        subject_attendance_list.append({
            'subject': subj,
            'total': tot,
            'present': pres,
            'late': late,
            'absent': absent,
            'percentage': pct,
            'marks_avg': mark_avg,
        })
        radar_labels.append(subj.code)
        radar_data.append(mark_avg)

    # Recent marks
    recent_marks = student.marks.select_related('examination__subject').order_by('-examination__date')[:5]

    # Upcoming examinations for student's subjects
    today = date.today()
    upcoming_exams = Examination.objects.filter(
        subject__students=student,
        date__gte=today
    ).order_by('date')[:5]

    context = {
        'student': student,
        'overall_attendance': overall_attendance,
        'gpa': gpa,
        'overall_percentage': overall_percentage,
        'enrolled_count': enrolled_subjects.count(),
        'subject_attendance_list': subject_attendance_list,
        'recent_marks': recent_marks,
        'upcoming_exams': upcoming_exams,
        'radar_labels_json': json.dumps(radar_labels),
        'radar_data_json': json.dumps(radar_data),
    }
    return render(request, 'dashboard/student_dashboard.html', context)
