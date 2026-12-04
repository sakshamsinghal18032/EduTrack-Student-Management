"""
Management command to seed realistic demo data for EduTrack.
Populates admin, faculty, students, subjects, attendance, and exam marks.
"""

from datetime import date, timedelta
import random

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.db import transaction

from attendance.models import AttendanceRecord
from examinations.models import Examination, Mark
from faculty.models import FacultyProfile
from students.models import StudentProfile
from subjects.models import Subject

User = get_user_model()


class Command(BaseCommand):
    help = 'Seeds database with realistic demo data for EduTrack'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear all existing data before seeding',
        )

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE('Starting EduTrack demo data seeding...'))

        if options.get('clear'):
            self.stdout.write(self.style.WARNING('Clearing existing data...'))
            Mark.objects.all().delete()
            Examination.objects.all().delete()
            AttendanceRecord.objects.all().delete()
            Subject.objects.all().delete()
            StudentProfile.objects.all().delete()
            FacultyProfile.objects.all().delete()
            User.objects.all().delete()

        with transaction.atomic():
            # 1. Create Admin
            admin_user, created = User.objects.get_or_create(
                username='admin',
                defaults={
                    'email': 'admin@edutrack.edu',
                    'first_name': 'Dr. Rajesh',
                    'last_name': 'Verma',
                    'role': 'admin',
                    'is_staff': True,
                    'is_superuser': True,
                }
            )
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write(self.style.SUCCESS(f'Created/Updated Admin: admin / admin123'))

            # 2. Create Faculty
            faculty_data = [
                {
                    'username': 'prof.sharma',
                    'email': 'anita.sharma@edutrack.edu',
                    'first_name': 'Anita',
                    'last_name': 'Sharma',
                    'employee_id': 'FAC20210001',
                    'department': 'Computer Science',
                    'designation': 'Professor',
                    'phone': '+919876543001',
                    'specialization': 'Algorithms & Machine Learning',
                    'date_of_joining': date(2021, 6, 15),
                    'qualification': 'Ph.D. Computer Science (IIT Delhi)',
                },
                {
                    'username': 'prof.gupta',
                    'email': 'vikram.gupta@edutrack.edu',
                    'first_name': 'Vikram',
                    'last_name': 'Gupta',
                    'employee_id': 'FAC20210002',
                    'department': 'Electronics',
                    'designation': 'Associate Professor',
                    'phone': '+919876543002',
                    'specialization': 'VLSI & Embedded Systems',
                    'date_of_joining': date(2021, 8, 1),
                    'qualification': 'Ph.D. Microelectronics (IISc)',
                },
                {
                    'username': 'prof.singh',
                    'email': 'meena.singh@edutrack.edu',
                    'first_name': 'Meena',
                    'last_name': 'Singh',
                    'employee_id': 'FAC20220003',
                    'department': 'Mechanical',
                    'designation': 'Assistant Professor',
                    'phone': '+919876543003',
                    'specialization': 'Thermal Engineering & CFD',
                    'date_of_joining': date(2022, 1, 10),
                    'qualification': 'M.Tech, Ph.D. Mechanical Engg',
                },
                {
                    'username': 'prof.patel',
                    'email': 'suresh.patel@edutrack.edu',
                    'first_name': 'Suresh',
                    'last_name': 'Patel',
                    'employee_id': 'FAC20220004',
                    'department': 'Computer Science',
                    'designation': 'Assistant Professor',
                    'phone': '+919876543004',
                    'specialization': 'Database Systems & Cloud Computing',
                    'date_of_joining': date(2022, 7, 20),
                    'qualification': 'M.Tech Computer Science (NITK)',
                },
                {
                    'username': 'prof.reddy',
                    'email': 'lakshmi.reddy@edutrack.edu',
                    'first_name': 'Lakshmi',
                    'last_name': 'Reddy',
                    'employee_id': 'FAC20210005',
                    'department': 'Electrical',
                    'designation': 'Associate Professor',
                    'phone': '+919876543005',
                    'specialization': 'Power Systems & Renewable Energy',
                    'date_of_joining': date(2021, 11, 5),
                    'qualification': 'Ph.D. Electrical Engineering (IIT Bombay)',
                },
            ]

            faculty_profiles = {}
            for fd in faculty_data:
                u, _ = User.objects.get_or_create(
                    username=fd['username'],
                    defaults={
                        'email': fd['email'],
                        'first_name': fd['first_name'],
                        'last_name': fd['last_name'],
                        'role': 'faculty',
                    }
                )
                u.set_password('faculty123')
                u.save()

                fp, _ = FacultyProfile.objects.get_or_create(
                    user=u,
                    defaults={
                        'employee_id': fd['employee_id'],
                        'department': fd['department'],
                        'designation': fd['designation'],
                        'phone': fd['phone'],
                        'specialization': fd['specialization'],
                        'date_of_joining': fd['date_of_joining'],
                        'qualification': fd['qualification'],
                    }
                )
                faculty_profiles[fd['username']] = fp

            self.stdout.write(self.style.SUCCESS(f'Created {len(faculty_profiles)} Faculty profiles.'))

            # 3. Create 25 Students
            raw_students = [
                # Computer Science (5)
                ('rahul.kumar', 'rahul.kumar@edutrack.edu', 'Rahul', 'Kumar', 'CS20230001', 'Computer Science', 3, 'Male', 'B+', date(2004, 3, 14), '+919876501001', 'Anil Kumar', '+919876502001'),
                ('priya.sharma', 'priya.sharma@edutrack.edu', 'Priya', 'Sharma', 'CS20230002', 'Computer Science', 3, 'Female', 'O+', date(2004, 7, 22), '+919876501002', 'Sunil Sharma', '+919876502002'),
                ('amit.patel', 'amit.patel@edutrack.edu', 'Amit', 'Patel', 'CS20230003', 'Computer Science', 3, 'Male', 'A+', date(2004, 11, 5), '+919876501003', 'Ramesh Patel', '+919876502003'),
                ('sneha.verma', 'sneha.verma@edutrack.edu', 'Sneha', 'Verma', 'CS20230004', 'Computer Science', 4, 'Female', 'AB+', date(2003, 9, 18), '+919876501004', 'Mahesh Verma', '+919876502004'),
                ('rohan.joshi', 'rohan.joshi@edutrack.edu', 'Rohan', 'Joshi', 'CS20230005', 'Computer Science', 5, 'Male', 'O-', date(2003, 1, 30), '+919876501005', 'Dinesh Joshi', '+919876502005'),

                # Electronics (5)
                ('ananya.iyer', 'ananya.iyer@edutrack.edu', 'Ananya', 'Iyer', 'EC20230001', 'Electronics', 3, 'Female', 'A+', date(2004, 5, 12), '+919876501006', 'Subramaniam Iyer', '+919876502006'),
                ('karthik.nair', 'karthik.nair@edutrack.edu', 'Karthik', 'Nair', 'EC20230002', 'Electronics', 3, 'Male', 'B+', date(2004, 8, 9), '+919876501007', 'Gopinath Nair', '+919876502007'),
                ('pooja.hegde', 'pooja.hegde@edutrack.edu', 'Pooja', 'Hegde', 'EC20230003', 'Electronics', 4, 'Female', 'O+', date(2003, 12, 14), '+919876501008', 'Santosh Hegde', '+919876502008'),
                ('varun.reddy', 'varun.reddy@edutrack.edu', 'Varun', 'Reddy', 'EC20230004', 'Electronics', 5, 'Male', 'AB-', date(2003, 4, 3), '+919876501009', 'Naveen Reddy', '+919876502009'),
                ('divya.menon', 'divya.menon@edutrack.edu', 'Divya', 'Menon', 'EC20230005', 'Electronics', 6, 'Female', 'B-', date(2002, 10, 25), '+919876501010', 'Pradeep Menon', '+919876502010'),

                # Mechanical (5)
                ('rajesh.pillai', 'rajesh.pillai@edutrack.edu', 'Rajesh', 'Pillai', 'ME20230001', 'Mechanical', 3, 'Male', 'O+', date(2004, 2, 17), '+919876501011', 'Raghavan Pillai', '+919876502011'),
                ('deepa.das', 'deepa.das@edutrack.edu', 'Deepa', 'Das', 'ME20230002', 'Mechanical', 3, 'Female', 'A-', date(2004, 6, 8), '+919876501012', 'Arun Das', '+919876502012'),
                ('siddharth.sen', 'siddharth.sen@edutrack.edu', 'Siddharth', 'Sen', 'ME20230003', 'Mechanical', 4, 'Male', 'B+', date(2003, 8, 19), '+919876501013', 'Bikash Sen', '+919876502013'),
                ('kavita.rao', 'kavita.rao@edutrack.edu', 'Kavita', 'Rao', 'ME20230004', 'Mechanical', 5, 'Female', 'AB+', date(2003, 3, 11), '+919876501014', 'Mohan Rao', '+919876502014'),
                ('nikhil.bhat', 'nikhil.bhat@edutrack.edu', 'Nikhil', 'Bhat', 'ME20230005', 'Mechanical', 6, 'Male', 'O+', date(2002, 11, 2), '+919876501015', 'Kishore Bhat', '+919876502015'),

                # Civil (5)
                ('arjun.kapoor', 'arjun.kapoor@edutrack.edu', 'Arjun', 'Kapoor', 'CE20230001', 'Civil', 3, 'Male', 'B+', date(2004, 4, 15), '+919876501016', 'Sanjay Kapoor', '+919876502016'),
                ('meera.nambiar', 'meera.nambiar@edutrack.edu', 'Meera', 'Nambiar', 'CE20230002', 'Civil', 3, 'Female', 'A+', date(2004, 9, 27), '+919876501017', 'Unnikrishnan Nambiar', '+919876502017'),
                ('tanmay.roy', 'tanmay.roy@edutrack.edu', 'Tanmay', 'Roy', 'CE20230003', 'Civil', 4, 'Male', 'O+', date(2003, 6, 21), '+919876501018', 'Debabrata Roy', '+919876502018'),
                ('shreya.ghosh', 'shreya.ghosh@edutrack.edu', 'Shreya', 'Ghosh', 'CE20230004', 'Civil', 5, 'Female', 'AB-', date(2003, 1, 14), '+919876501019', 'Sourav Ghosh', '+919876502019'),
                ('aditya.roy', 'aditya.roy@edutrack.edu', 'Aditya', 'Roy', 'CE20230005', 'Civil', 6, 'Male', 'B-', date(2002, 7, 9), '+919876501020', 'Alok Roy', '+919876502020'),

                # Electrical (5)
                ('manish.pandey', 'manish.pandey@edutrack.edu', 'Manish', 'Pandey', 'EE20230001', 'Electrical', 3, 'Male', 'O+', date(2004, 5, 29), '+919876501021', 'Rajan Pandey', '+919876502021'),
                ('neha.kulkarni', 'neha.kulkarni@edutrack.edu', 'Neha', 'Kulkarni', 'EE20230002', 'Electrical', 3, 'Female', 'A+', date(2004, 8, 16), '+919876501022', 'Pramod Kulkarni', '+919876502022'),
                ('vivek.oberoi', 'vivek.oberoi@edutrack.edu', 'Vivek', 'Oberoi', 'EE20230003', 'Electrical', 4, 'Male', 'B+', date(2003, 10, 4), '+919876501023', 'Suresh Oberoi', '+919876502023'),
                ('ritu.chauhan', 'ritu.chauhan@edutrack.edu', 'Ritu', 'Chauhan', 'EE20230004', 'Electrical', 5, 'Female', 'O-', date(2003, 2, 28), '+919876501024', 'Vijay Chauhan', '+919876502024'),
                ('gaurav.saxena', 'gaurav.saxena@edutrack.edu', 'Gaurav', 'Saxena', 'EE20230005', 'Electrical', 6, 'Male', 'AB+', date(2002, 12, 19), '+919876501025', 'Harish Saxena', '+919876502025'),
            ]

            student_profiles = []
            students_by_dept = {}

            for item in raw_students:
                uname, email, fname, lname, enr, dept, sem, gender, blood, dob, phone, gname, gphone = item
                u, _ = User.objects.get_or_create(
                    username=uname,
                    defaults={
                        'email': email,
                        'first_name': fname,
                        'last_name': lname,
                        'role': 'student',
                    }
                )
                u.set_password('student123')
                u.save()

                sp, _ = StudentProfile.objects.get_or_create(
                    user=u,
                    defaults={
                        'enrollment_number': enr,
                        'department': dept,
                        'current_semester': sem,
                        'gender': gender,
                        'blood_group': blood,
                        'date_of_birth': dob,
                        'phone': phone,
                        'guardian_name': gname,
                        'guardian_phone': gphone,
                        'address': f'Sector {random.randint(1, 25)}, Campus Enclave, Tech City',
                        'admission_date': date(2023, 8, 1),
                    }
                )
                student_profiles.append(sp)
                students_by_dept.setdefault(dept, []).append(sp)

            self.stdout.write(self.style.SUCCESS(f'Created {len(student_profiles)} Students across 5 departments.'))

            # 4. Create 12 Subjects
            subject_defs = [
                ('CS201', 'Data Structures & Algorithms', 4, 3, 'Computer Science', 'prof.sharma'),
                ('CS301', 'Database Management Systems', 4, 3, 'Computer Science', 'prof.patel'),
                ('CS202', 'Object Oriented Programming', 3, 3, 'Computer Science', 'prof.sharma'),
                ('CS303', 'Operating Systems', 4, 4, 'Computer Science', 'prof.patel'),
                ('EC201', 'Digital Signal Processing', 4, 3, 'Electronics', 'prof.gupta'),
                ('EC202', 'Microprocessors & Microcontrollers', 4, 3, 'Electronics', 'prof.gupta'),
                ('ME201', 'Thermodynamics & Heat Transfer', 4, 3, 'Mechanical', 'prof.singh'),
                ('ME202', 'Fluid Mechanics & Machinery', 3, 3, 'Mechanical', 'prof.singh'),
                ('CE201', 'Structural Analysis', 4, 3, 'Civil', None),
                ('CE202', 'Environmental Engineering', 3, 3, 'Civil', None),
                ('EE201', 'Electrical Machines', 4, 3, 'Electrical', 'prof.reddy'),
                ('EE202', 'Power Electronics', 4, 3, 'Electrical', 'prof.reddy'),
            ]

            created_subjects = []
            for code, name, credits, sem, dept, fac_key in subject_defs:
                fac = faculty_profiles.get(fac_key) if fac_key else None
                s, _ = Subject.objects.get_or_create(
                    code=code,
                    defaults={
                        'name': name,
                        'credits': credits,
                        'semester': sem,
                        'department': dept,
                        'faculty': fac,
                    }
                )
                # Enroll departmental students in the subject
                dept_students = students_by_dept.get(dept, [])
                s.students.set(dept_students)
                created_subjects.append(s)

            self.stdout.write(self.style.SUCCESS(f'Created {len(created_subjects)} Subjects and enrolled students.'))

            # 5. Create Attendance Records for last 20 weekdays
            self.stdout.write(self.style.NOTICE('Generating attendance records...'))
            today = date.today()
            attendance_count = 0

            # Generate dates for past 20 working days
            working_dates = []
            curr = today - timedelta(days=1)
            while len(working_dates) < 20:
                if curr.weekday() < 5:  # Monday to Friday
                    working_dates.append(curr)
                curr -= timedelta(days=1)
            working_dates.reverse()

            status_choices = ['Present', 'Present', 'Present', 'Present', 'Late', 'Absent']

            for subj in created_subjects:
                enrolled = subj.students.all()
                marker = subj.faculty.user if subj.faculty else admin_user

                for d in working_dates:
                    for student in enrolled:
                        # Bias high attendance: 75% Present, 15% Late, 10% Absent
                        # Give Rahul Kumar and Priya Sharma solid attendance
                        if student.enrollment_number in ('CS20230001', 'CS20230002'):
                            chosen_status = random.choices(['Present', 'Late', 'Absent'], weights=[85, 10, 5])[0]
                        else:
                            chosen_status = random.choices(['Present', 'Late', 'Absent'], weights=[75, 15, 10])[0]

                        AttendanceRecord.objects.get_or_create(
                            student=student,
                            subject=subj,
                            date=d,
                            defaults={
                                'status': chosen_status,
                                'marked_by': marker,
                            }
                        )
                        attendance_count += 1

            self.stdout.write(self.style.SUCCESS(f'Created {attendance_count} Attendance records.'))

            # 6. Create Examinations & Marks
            self.stdout.write(self.style.NOTICE('Generating examinations and marks...'))
            exam_defs = [
                ('CS201', 'Midterm Examination 1', 'Midterm', today - timedelta(days=25), 50, 20),
                ('CS201', 'Quiz 1: Trees & Graphs', 'Quiz', today - timedelta(days=10), 20, 8),
                ('CS301', 'Midterm Examination 1', 'Midterm', today - timedelta(days=24), 50, 20),
                ('CS301', 'Lab Assignment: SQL & Normalization', 'Assignment', today - timedelta(days=8), 25, 10),
                ('CS202', 'OOP Project Evaluation', 'Assignment', today - timedelta(days=12), 30, 12),
                ('EC201', 'Midterm Examination 1', 'Midterm', today - timedelta(days=22), 50, 20),
                ('EC202', 'Microcontroller Lab Quiz', 'Quiz', today - timedelta(days=14), 20, 8),
                ('ME201', 'Midterm Examination 1', 'Midterm', today - timedelta(days=20), 50, 20),
                ('EE201', 'Midterm Examination 1', 'Midterm', today - timedelta(days=18), 50, 20),
                ('CE201', 'Midterm Examination 1', 'Midterm', today - timedelta(days=16), 50, 20),
            ]

            total_marks_created = 0
            for code, name, etype, edate, total, passing in exam_defs:
                subj = Subject.objects.filter(code=code).first()
                if not subj:
                    continue

                exam, _ = Examination.objects.get_or_create(
                    name=name,
                    subject=subj,
                    defaults={
                        'exam_type': etype,
                        'date': edate,
                        'total_marks': total,
                        'passing_marks': passing,
                    }
                )

                enrolled = subj.students.all()
                for student in enrolled:
                    # Realistic bell-curve score distribution: mean around 72%
                    if student.enrollment_number == 'CS20230001':  # Rahul Kumar: high achiever
                        score_pct = random.uniform(85, 96)
                    elif student.enrollment_number == 'CS20230002':  # Priya Sharma: top student
                        score_pct = random.uniform(88, 98)
                    else:
                        score_pct = min(100, max(28, random.gauss(72, 14)))

                    obtained = round((score_pct / 100.0) * total, 1)
                    obtained = min(float(total), max(0.0, obtained))

                    Mark.objects.update_or_create(
                        student=student,
                        examination=exam,
                        defaults={
                            'marks_obtained': obtained,
                            'remarks': 'Good performance' if obtained >= passing else 'Needs improvement',
                        }
                    )
                    total_marks_created += 1

            self.stdout.write(self.style.SUCCESS(f'Created {len(exam_defs)} Examinations and {total_marks_created} Marks records.'))

        self.stdout.write(self.style.SUCCESS('\n========================================'))
        self.stdout.write(self.style.SUCCESS('✅ EduTrack Demo Data Seeded Successfully!'))
        self.stdout.write(self.style.SUCCESS('========================================'))
        self.stdout.write(self.style.NOTICE('Demo Credentials:'))
        self.stdout.write(self.style.NOTICE('  👑 Admin:   admin        / admin123'))
        self.stdout.write(self.style.NOTICE('  👨‍🏫 Faculty: prof.sharma  / faculty123'))
        self.stdout.write(self.style.NOTICE('  👨‍🎓 Student: rahul.kumar  / student123'))
        self.stdout.write(self.style.SUCCESS('========================================\n'))
