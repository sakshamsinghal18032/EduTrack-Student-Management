"""
RESTful JSON API endpoints for EduTrack.
Supports role-based filtering, authentication checks, and standard HTTP error codes.
"""

from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg
from django.http import JsonResponse
from django.shortcuts import get_object_or_404

from attendance.models import AttendanceRecord
from examinations.models import Mark
from faculty.models import FacultyProfile
from students.models import StudentProfile
from subjects.models import Subject


@login_required
def api_students(request):
    """
    GET /api/students/
    List students with core profile data. Admin only.
    """
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized. Admin access required.'}, status=403)

    students = StudentProfile.objects.select_related('user').all()
    data = []
    for s in students:
        data.append({
            'id': s.id,
            'enrollment_number': s.enrollment_number,
            'first_name': s.user.first_name,
            'last_name': s.user.last_name,
            'email': s.user.email,
            'department': s.department,
            'current_semester': s.current_semester,
            'attendance_percentage': s.get_attendance_percentage(),
            'gpa': s.get_gpa(),
        })

    return JsonResponse({'count': len(data), 'students': data}, status=200)


@login_required
def api_student_detail(request, pk):
    """
    GET /api/students/<pk>/
    Single student detailed information. Admin or student themselves.
    """
    s = get_object_or_404(StudentProfile.objects.select_related('user'), pk=pk)

    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != s.pk:
            return JsonResponse({'error': 'Unauthorized. You can only view your own data.'}, status=403)

    enrolled = list(s.subjects.values('id', 'code', 'name', 'credits'))

    return JsonResponse({
        'student': {
            'id': s.id,
            'enrollment_number': s.enrollment_number,
            'first_name': s.user.first_name,
            'last_name': s.user.last_name,
            'email': s.user.email,
            'department': s.department,
            'current_semester': s.current_semester,
            'phone': s.phone,
            'admission_date': s.admission_date.isoformat() if s.admission_date else None,
            'attendance_percentage': s.get_attendance_percentage(),
            'overall_percentage': s.get_overall_percentage(),
            'gpa': s.get_gpa(),
            'enrolled_subjects': enrolled,
        }
    }, status=200)


@login_required
def api_faculty(request):
    """
    GET /api/faculty/
    List faculty members. Admin only.
    """
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized. Admin access required.'}, status=403)

    faculty_list = FacultyProfile.objects.select_related('user').all()
    data = []
    for f in faculty_list:
        data.append({
            'id': f.id,
            'employee_id': f.employee_id,
            'first_name': f.user.first_name,
            'last_name': f.user.last_name,
            'email': f.user.email,
            'department': f.department,
            'designation': f.designation,
            'specialization': f.specialization,
            'subjects_count': f.subjects.count(),
        })

    return JsonResponse({'count': len(data), 'faculty': data}, status=200)


@login_required
def api_subjects(request):
    """
    GET /api/subjects/
    List subjects. Accessible to all authenticated users.
    """
    subjects = Subject.objects.select_related('faculty__user').all()
    data = []
    for s in subjects:
        data.append({
            'id': s.id,
            'code': s.code,
            'name': s.name,
            'credits': s.credits,
            'semester': s.semester,
            'department': s.department,
            'faculty': s.faculty.get_full_name() if s.faculty else None,
            'enrolled_count': s.students.count(),
        })

    return JsonResponse({'count': len(data), 'subjects': data}, status=200)


@login_required
def api_attendance(request, student_id):
    """
    GET /api/attendance/<student_id>/
    Attendance records and metrics for a student.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=student_id)

    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != student.pk:
            return JsonResponse({'error': 'Unauthorized access.'}, status=403)

    records = AttendanceRecord.objects.filter(student=student).select_related('subject')

    if request.user.role == 'faculty':
        records = records.filter(subject__faculty=request.user.faculty_profile)

    records_data = []
    for r in records:
        records_data.append({
            'date': r.date.isoformat(),
            'subject_code': r.subject.code,
            'subject_name': r.subject.name,
            'status': r.status,
        })

    return JsonResponse({
        'student': student.get_full_name(),
        'enrollment_number': student.enrollment_number,
        'overall_percentage': student.get_attendance_percentage(),
        'records_count': len(records_data),
        'records': records_data,
    }, status=200)


@login_required
def api_marks(request, student_id):
    """
    GET /api/marks/<student_id>/
    Marks and grades for a student.
    """
    student = get_object_or_404(StudentProfile.objects.select_related('user'), pk=student_id)

    if request.user.role == 'student':
        if not hasattr(request.user, 'student_profile') or request.user.student_profile.pk != student.pk:
            return JsonResponse({'error': 'Unauthorized access.'}, status=403)

    marks = Mark.objects.filter(student=student).select_related('examination__subject')

    if request.user.role == 'faculty':
        marks = marks.filter(examination__subject__faculty=request.user.faculty_profile)

    marks_data = []
    for m in marks:
        marks_data.append({
            'examination': m.examination.name,
            'exam_type': m.examination.exam_type,
            'subject_code': m.examination.subject.code,
            'marks_obtained': float(m.marks_obtained),
            'total_marks': m.examination.total_marks,
            'percentage': m.percentage,
            'grade': m.grade,
            'is_pass': m.is_pass,
        })

    return JsonResponse({
        'student': student.get_full_name(),
        'enrollment_number': student.enrollment_number,
        'gpa': student.get_gpa(),
        'marks_count': len(marks_data),
        'marks': marks_data,
    }, status=200)


@login_required
def api_dashboard_stats(request):
    """
    GET /api/dashboard/stats/
    High level counts and system metrics. Admin only.
    """
    if request.user.role != 'admin':
        return JsonResponse({'error': 'Unauthorized. Admin access required.'}, status=403)

    dept_counts = dict(
        StudentProfile.objects.values_list('department').annotate(c=Count('id'))
    )

    all_marks = Mark.objects.select_related('examination').all()
    pass_count = sum(1 for m in all_marks if m.is_pass)
    fail_count = len(all_marks) - pass_count

    return JsonResponse({
        'total_students': StudentProfile.objects.count(),
        'total_faculty': FacultyProfile.objects.count(),
        'total_subjects': Subject.objects.count(),
        'department_distribution': dept_counts,
        'pass_fail': {
            'passed': pass_count,
            'failed': fail_count,
        }
    }, status=200)
