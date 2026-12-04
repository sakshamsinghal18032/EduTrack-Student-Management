"""
Views for attendance tracking: bulk marking, reports, student personal view, and CSV export.
"""

import csv
from datetime import date, datetime
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import faculty_required
from subjects.models import Subject
from students.models import StudentProfile
from .forms import AttendanceFilterForm
from .models import AttendanceRecord


@faculty_required
def mark_attendance(request):
    """
    Mark or edit bulk daily attendance for enrolled students of a subject.
    Faculty can only mark for their assigned subjects. Admin can mark for any subject.
    """
    user = request.user
    if user.role == 'faculty':
        if not hasattr(user, 'faculty_profile'):
            messages.error(request, 'Faculty profile not found.')
            return redirect('dashboard:dashboard')
        available_subjects = Subject.objects.filter(faculty=user.faculty_profile)
    else:
        available_subjects = Subject.objects.all()

    selected_subject_id = request.GET.get('subject') or request.POST.get('subject_id')
    selected_date_str = request.GET.get('date') or request.POST.get('date')

    selected_subject = None
    selected_date = None
    students_with_status = []

    if selected_subject_id:
        try:
            selected_subject = available_subjects.get(pk=selected_subject_id)
        except Subject.DoesNotExist:
            messages.error(request, 'Invalid or unauthorized subject selected.')
            return redirect('attendance:mark')

    if selected_date_str:
        try:
            selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
            if selected_date > date.today():
                messages.error(request, 'Cannot mark attendance for future dates.')
                selected_date = date.today()
        except ValueError:
            selected_date = date.today()
    else:
        selected_date = date.today()

    # Handle POST submission: save attendance records
    if request.method == 'POST' and selected_subject:
        # Check date
        post_date_str = request.POST.get('attendance_date')
        try:
            post_date = datetime.strptime(post_date_str, '%Y-%m-%d').date()
            if post_date > date.today():
                messages.error(request, 'Cannot record attendance for future dates.')
                return redirect(f"{request.path}?subject={selected_subject.pk}&date={date.today().isoformat()}")
        except (ValueError, TypeError):
            post_date = date.today()

        enrolled_students = selected_subject.students.select_related('user').all()
        saved_count = 0

        try:
            with transaction.atomic():
                for student in enrolled_students:
                    status_key = f'status_{student.pk}'
                    status_val = request.POST.get(status_key, 'Present')
                    if status_val not in ('Present', 'Absent', 'Late'):
                        status_val = 'Present'

                    AttendanceRecord.objects.update_or_create(
                        student=student,
                        subject=selected_subject,
                        date=post_date,
                        defaults={
                            'status': status_val,
                            'marked_by': user,
                        }
                    )
                    saved_count += 1

            messages.success(request, f'Attendance recorded successfully for {saved_count} students on {post_date.strftime("%d %b %Y")}!')
            return redirect(f"{request.path}?subject={selected_subject.pk}&date={post_date.isoformat()}")
        except Exception as e:
            messages.error(request, f'Error saving attendance: {str(e)}')

    # Fetch enrolled students and their existing attendance status for selected_date
    if selected_subject and selected_date:
        enrolled_students = selected_subject.students.select_related('user').order_by('enrollment_number')
        existing_records = {
            r.student_id: r.status
            for r in AttendanceRecord.objects.filter(
                subject=selected_subject,
                date=selected_date
            )
        }

        for student in enrolled_students:
            students_with_status.append({
                'student': student,
                'status': existing_records.get(student.pk, 'Present'),
            })

    context = {
        'available_subjects': available_subjects,
        'selected_subject': selected_subject,
        'selected_date': selected_date,
        'selected_date_str': selected_date.isoformat() if selected_date else date.today().isoformat(),
        'students_with_status': students_with_status,
        'max_date': date.today().isoformat(),
    }
    return render(request, 'attendance/attendance_mark.html', context)


@login_required
def attendance_report(request):
    """
    Comprehensive attendance report.
    Faculty see only their subjects. Admin sees all. Students redirected to personal attendance.
    """
    if request.user.role == 'student':
        return redirect('attendance:my_attendance')

    user = request.user
    if user.role == 'faculty':
        if not hasattr(user, 'faculty_profile'):
            messages.error(request, 'Faculty profile not found.')
            return redirect('dashboard:dashboard')
        subjects = Subject.objects.filter(faculty=user.faculty_profile)
    else:
        subjects = Subject.objects.all()

    subject_id = request.GET.get('subject')
    date_from_str = request.GET.get('date_from', '')
    date_to_str = request.GET.get('date_to', '')

    selected_subject = None
    report_data = []
    overall_stats = {'total_classes': 0, 'avg_percentage': 0.0}

    if subject_id:
        try:
            selected_subject = subjects.get(pk=subject_id)
        except Subject.DoesNotExist:
            messages.error(request, 'Subject not found or unauthorized.')
            return redirect('attendance:report')

        records_qs = AttendanceRecord.objects.filter(subject=selected_subject)

        if date_from_str:
            try:
                date_from = datetime.strptime(date_from_str, '%Y-%m-%d').date()
                records_qs = records_qs.filter(date__gte=date_from)
            except ValueError:
                pass

        if date_to_str:
            try:
                date_to = datetime.strptime(date_to_str, '%Y-%m-%d').date()
                records_qs = records_qs.filter(date__lte=date_to)
            except ValueError:
                pass

        # Total distinct dates classes were held
        total_classes = records_qs.values('date').distinct().count()
        overall_stats['total_classes'] = total_classes

        # Calculate per-student stats
        enrolled_students = selected_subject.students.select_related('user').order_by('enrollment_number')
        percentages = []

        for student in enrolled_students:
            stu_records = records_qs.filter(student=student)
            tot = stu_records.count()
            pres = stu_records.filter(status='Present').count()
            late = stu_records.filter(status='Late').count()
            absent = stu_records.filter(status='Absent').count()
            pct = round((pres + 0.5 * late) / tot * 100, 1) if tot > 0 else 0.0
            percentages.append(pct)

            report_data.append({
                'student': student,
                'total': tot,
                'present': pres,
                'late': late,
                'absent': absent,
                'percentage': pct,
            })

        if percentages:
            overall_stats['avg_percentage'] = round(sum(percentages) / len(percentages), 1)

    context = {
        'subjects': subjects,
        'selected_subject': selected_subject,
        'report_data': report_data,
        'overall_stats': overall_stats,
        'date_from': date_from_str,
        'date_to': date_to_str,
    }
    return render(request, 'attendance/attendance_report.html', context)


@login_required
def student_attendance(request, student_id=None):
    """
    View attendance for an individual student across all their enrolled subjects.
    Students can only view their own attendance.
    """
    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile'):
            messages.error(request, 'Student profile not found.')
            return redirect('dashboard:dashboard')
        student = request.user.student_profile
    else:
        if student_id:
            student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=student_id)
        else:
            messages.error(request, 'Student ID required.')
            return redirect('dashboard:dashboard')

    enrolled_subjects = student.subjects.select_related('faculty__user').all()
    subject_breakdowns = []
    total_pres = 0
    total_late = 0
    total_abs = 0
    total_classes = 0

    for subj in enrolled_subjects:
        records = student.attendance_records.filter(subject=subj).order_by('-date')
        tot = records.count()
        pres = records.filter(status='Present').count()
        late = records.filter(status='Late').count()
        absent = records.filter(status='Absent').count()
        pct = round((pres + 0.5 * late) / tot * 100, 1) if tot > 0 else 0.0

        total_pres += pres
        total_late += late
        total_abs += absent
        total_classes += tot

        subject_breakdowns.append({
            'subject': subj,
            'total': tot,
            'present': pres,
            'late': late,
            'absent': absent,
            'percentage': pct,
            'recent_records': records[:10],
        })

    overall_pct = round((total_pres + 0.5 * total_late) / total_classes * 100, 1) if total_classes > 0 else 0.0

    context = {
        'student': student,
        'subject_breakdowns': subject_breakdowns,
        'overall_pct': overall_pct,
        'total_classes': total_classes,
        'total_pres': total_pres,
        'total_late': total_late,
        'total_abs': total_abs,
    }
    return render(request, 'attendance/student_attendance.html', context)


@login_required
def export_attendance_csv(request):
    """
    Export attendance report to CSV.
    Accessible to Admin, and Faculty for their subjects.
    """
    if request.user.role == 'student':
        messages.error(request, 'Export restricted.')
        return redirect('dashboard:dashboard')

    subject_id = request.GET.get('subject')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="edutrack_attendance.csv"'

    writer = csv.writer(response)
    writer.writerow(['Enrollment No', 'Student Name', 'Subject Code', 'Subject Name', 'Date', 'Status'])

    records = AttendanceRecord.objects.select_related('student__user', 'subject')

    if request.user.role == 'faculty':
        records = records.filter(subject__faculty=request.user.faculty_profile)

    if subject_id:
        records = records.filter(subject_id=subject_id)

    date_from = request.GET.get('date_from')
    if date_from:
        records = records.filter(date__gte=date_from)
    date_to = request.GET.get('date_to')
    if date_to:
        records = records.filter(date__lte=date_to)

    records = records.order_by('-date', 'subject__code', 'student__enrollment_number')

    for r in records:
        writer.writerow([
            r.student.enrollment_number,
            r.student.get_full_name(),
            r.subject.code,
            r.subject.name,
            r.date.strftime('%Y-%m-%d'),
            r.status,
        ])

    return response
