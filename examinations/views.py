"""
Views for examination management, bulk marks entry, results analysis, and CSV export.
"""

import csv
import json
from decimal import Decimal
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Avg, Max, Min, Count, Q
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404

from accounts.decorators import faculty_required
from subjects.models import Subject
from students.models import StudentProfile
from .forms import ExaminationForm
from .models import Examination, Mark


@login_required
def exam_list(request):
    """
    List examinations with filter by subject and exam type.
    """
    queryset = Examination.objects.select_related('subject__faculty__user').annotate(
        marks_count=Count('marks')
    )

    if request.user.role == 'student' and hasattr(request.user, 'student_profile'):
        # Show exams for enrolled subjects
        queryset = queryset.filter(subject__students=request.user.student_profile)
    elif request.user.role == 'faculty' and hasattr(request.user, 'faculty_profile'):
        # Highlight or filter for faculty's subjects optionally
        pass

    subject_id = request.GET.get('subject')
    if subject_id:
        queryset = queryset.filter(subject_id=subject_id)

    exam_type = request.GET.get('exam_type')
    if exam_type:
        queryset = queryset.filter(exam_type=exam_type)

    queryset = queryset.order_by('-date', 'subject__code')

    paginator = Paginator(queryset, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    subjects = Subject.objects.all()
    if request.user.role == 'faculty' and hasattr(request.user, 'faculty_profile'):
        subjects = Subject.objects.filter(faculty=request.user.faculty_profile)

    context = {
        'page_obj': page_obj,
        'subjects': subjects,
        'selected_subject': subject_id,
        'selected_type': exam_type,
        'exam_types': [c[0] for c in Examination.EXAM_TYPE_CHOICES],
        'total_count': paginator.count,
    }
    return render(request, 'examinations/exam_list.html', context)


@faculty_required
def exam_create(request):
    """
    Create a new examination.
    Faculty can only create for their assigned subjects. Admin can create for any.
    """
    if request.method == 'POST':
        form = ExaminationForm(request.POST, user=request.user)
        if form.is_valid():
            exam = form.save()
            messages.success(request, f'Examination "{exam.name}" created successfully!')
            return redirect('examinations:marks_entry', pk=exam.pk)
        else:
            messages.error(request, 'Please resolve the errors highlighted below.')
    else:
        form = ExaminationForm(user=request.user)

    return render(request, 'examinations/exam_form.html', {
        'form': form,
        'title': 'Schedule New Examination',
        'is_edit': False
    })


@faculty_required
def marks_entry(request, pk):
    """
    Bulk marks entry for an examination.
    Displays all enrolled students with marks inputs and auto-calculated grades.
    """
    exam = get_object_or_404(
        Examination.objects.select_related('subject__faculty__user'),
        pk=pk
    )

    # Permission check for faculty: must teach this subject
    if request.user.role == 'faculty':
        if not hasattr(request.user, 'faculty_profile') or exam.subject.faculty_id != request.user.faculty_profile.pk:
            messages.error(request, 'You are only authorized to enter marks for your own subjects.')
            return redirect('examinations:list')

    enrolled_students = exam.subject.students.select_related('user').order_by('enrollment_number')
    existing_marks = {
        m.student_id: m
        for m in exam.marks.all()
    }

    if request.method == 'POST':
        saved_count = 0
        error_count = 0

        try:
            with transaction.atomic():
                for student in enrolled_students:
                    marks_val = request.POST.get(f'marks_{student.pk}', '').strip()
                    remarks_val = request.POST.get(f'remarks_{student.pk}', '').strip()

                    if marks_val != '':
                        try:
                            val = Decimal(marks_val)
                            if val < 0 or val > exam.total_marks:
                                error_count += 1
                                continue

                            Mark.objects.update_or_create(
                                student=student,
                                examination=exam,
                                defaults={
                                    'marks_obtained': val,
                                    'remarks': remarks_val,
                                }
                            )
                            saved_count += 1
                        except Exception:
                            error_count += 1

            if error_count > 0:
                messages.warning(request, f'Saved {saved_count} marks. {error_count} entries were invalid or skipped.')
            else:
                messages.success(request, f'Successfully recorded marks for {saved_count} students!')

            return redirect('examinations:results', pk=exam.pk)
        except Exception as e:
            messages.error(request, f'Error saving marks: {str(e)}')

    students_marks_list = []
    for student in enrolled_students:
        existing = existing_marks.get(student.pk)
        students_marks_list.append({
            'student': student,
            'mark': existing.marks_obtained if existing else '',
            'grade': existing.grade if existing else '',
            'remarks': existing.remarks if existing else '',
        })

    context = {
        'examination': exam,
        'students_marks': students_marks_list,
        'total_students': enrolled_students.count(),
    }
    return render(request, 'examinations/marks_entry.html', context)


@login_required
def exam_results(request, pk):
    """
    Detailed results view for an examination:
    Rank table, grade distribution chart data, class average, highest, lowest, pass rate.
    """
    exam = get_object_or_404(
        Examination.objects.select_related('subject__faculty__user'),
        pk=pk
    )

    marks_qs = exam.marks.select_related('student__user').order_by('-marks_obtained')

    # Aggregated stats
    stats = marks_qs.aggregate(
        avg=Avg('marks_obtained'),
        highest=Max('marks_obtained'),
        lowest=Min('marks_obtained'),
        total_graded=Count('id')
    )

    total_graded = stats['total_graded'] or 0
    passed_count = marks_qs.filter(marks_obtained__gte=exam.passing_marks).count()
    pass_pct = round((passed_count / total_graded * 100), 1) if total_graded > 0 else 0.0

    # Grade distribution counts
    grade_counts = {'A+': 0, 'A': 0, 'B+': 0, 'B': 0, 'C': 0, 'D': 0, 'F': 0}
    for m in marks_qs:
        if m.grade in grade_counts:
            grade_counts[m.grade] += 1

    # Format list with ranks
    ranked_results = []
    current_rank = 1
    for m in marks_qs:
        ranked_results.append({
            'rank': current_rank,
            'mark': m,
            'is_pass': m.marks_obtained >= exam.passing_marks,
        })
        current_rank += 1

    context = {
        'examination': exam,
        'results': ranked_results,
        'stats': {
            'avg': round(stats['avg'] or 0, 1),
            'highest': stats['highest'] or 0,
            'lowest': stats['lowest'] or 0,
            'total_graded': total_graded,
            'pass_count': passed_count,
            'fail_count': total_graded - passed_count,
            'pass_pct': pass_pct,
        },
        'grade_labels_json': json.dumps(list(grade_counts.keys())),
        'grade_data_json': json.dumps(list(grade_counts.values())),
    }
    return render(request, 'examinations/result_view.html', context)


@login_required
def export_marks_csv(request):
    """
    Export examination marks to CSV.
    """
    if request.user.role == 'student':
        messages.error(request, 'Export restricted.')
        return redirect('dashboard:dashboard')

    exam_id = request.GET.get('exam')
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="edutrack_marks.csv"'

    writer = csv.writer(response)
    writer.writerow([
        'Enrollment No', 'Student Name', 'Subject Code',
        'Examination Name', 'Exam Type', 'Date',
        'Marks Obtained', 'Total Marks', 'Percentage', 'Grade', 'Status', 'Remarks'
    ])

    marks_qs = Mark.objects.select_related('student__user', 'examination__subject')

    if request.user.role == 'faculty':
        marks_qs = marks_qs.filter(examination__subject__faculty=request.user.faculty_profile)

    if exam_id:
        marks_qs = marks_qs.filter(examination_id=exam_id)

    marks_qs = marks_qs.order_by('examination__date', 'student__enrollment_number')

    for m in marks_qs:
        writer.writerow([
            m.student.enrollment_number,
            m.student.get_full_name(),
            m.examination.subject.code,
            m.examination.name,
            m.examination.exam_type,
            m.examination.date.strftime('%Y-%m-%d'),
            m.marks_obtained,
            m.examination.total_marks,
            m.percentage,
            m.grade,
            'Pass' if m.is_pass else 'Fail',
            m.remarks,
        ])

    return response
