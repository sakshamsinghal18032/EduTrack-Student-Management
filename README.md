# 🎓 EduTrack — Smart Student Management System
### A Premium, Role-Based Academic Management SaaS Application

[![Python Version](https://img.shields.io/badge/Python-3.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue.svg)](https://www.python.org/)
[![Django Version](https://img.shields.io/badge/Django-5.2%20LTS-green.svg)](https://www.djangoproject.com/)
[![Database](https://img.shields.io/badge/Database-SQLite3%20(Zero--Config)-lightgrey.svg)](https://sqlite.org/)
[![Test Suite](https://img.shields.io/badge/Unit%20Tests-50%20Passed%20(100%25)-brightgreen.svg)]()
[![Design](https://img.shields.io/badge/UI%2FUX-Navy%20%7C%20Teal%20%7C%20White-00b4d8.svg)]()

---

## 📖 Table of Contents
1. [Project Overview](#-project-overview)
2. [Key Features by Role](#-key-features-by-role)
3. [Pre-Configured Demo Credentials](#-pre-configured-demo-credentials)
4. [Quick Start & Setup Instructions](#-quick-start--setup-instructions)
   - [macOS / Linux Setup](#1-macos--linux-terminal)
   - [Windows (PowerShell / Command Prompt) Setup](#2-windows-powershell--cmd)
   - [Visual Studio Code (VS Code) Setup](#3-visual-studio-code-vs-code-instructions)
5. [Database Seeding & Verification](#-database-seeding--verification)
6. [Automated Test Suite](#-automated-test-suite)
7. [Project Architecture & Directory Layout](#-project-architecture--directory-layout)
8. [RESTful JSON API & CSV Exports](#-restful-json-api--csv-exports)
9. [🎓 B.Tech CS Viva Voce & Technical Defense Guide](#-btech-cs-viva-voce--technical-defense-guide)

---

## 🌟 Project Overview

**EduTrack** is a full-featured, genuinely functional Django academic SaaS web application designed from scratch. It solves the academic administration challenge by providing streamlined, role-specific portals for **Admins**, **Faculty**, and **Students**.

Unlike static HTML mockups, EduTrack is backed by an SQLite relational database with seven normalized models, complete web-based CRUD operations, role-based access control (RBAC), live Chart.js visualizations, automated grading, attendance tracking, CSV exports, and RESTful JSON endpoints.

---

## 👥 Key Features by Role

### 👑 1. Administrator Portal
- **Dashboard**: High-level statistical counters, Department enrollment bar chart, 14-day daily attendance trend line chart, System Pass/Fail doughnut chart, Top 5 academic performers.
- **Student CRUD**: Complete web interface for enrolling, viewing, filtering, editing, and deleting students with regex validation.
- **Faculty CRUD**: Manage faculty staff across 5 engineering departments (CS, EC, ME, CE, EE).
- **Curriculum Catalog**: Create and maintain courses, assign lead instructors, and manage student enrollments.
- **Attendance & Exam Auditing**: View reports across all subjects and export data to CSV.

### 👨‍🏫 2. Faculty Portal
- **Assigned Courses**: Direct access to assigned subjects with real-time class averages and enrollment counts.
- **Daily Attendance Register**: Bulk attendance marking with quick action buttons (*Mark All Present* / *Mark All Absent*) and automatic calculation of attendance percentages.
- **Examination Management**: Schedule midterms, quizzes, and assignments; enter student marks in bulk with automated grade calculation (`A+`, `A`, `B+`, `B`, `C`, `D`, `F`).
- **Class Analytics**: Course average charts and ranked cohort scorecards.

### 👨‍🎓 3. Student Portal
- **Academic Overview**: Real-time Weighted GPA (10.0 scale) and overall aggregate marks percentage.
- **Course-by-Course Attendance**: Per-subject progress bars with institutional threshold alerts (&ge; 75% Good Standing, 60–74% Warning, < 60% Debarred).
- **Subject Mastery Radar**: Visual radar chart displaying subject-by-subject competencies.
- **Individual Performance Report**: Comprehensive, printable report card (`/students/<id>/report/`) containing GPA, full marks ledger, radar chart, and grade distribution.

---

## 🔑 Pre-Configured Demo Credentials

The included SQLite database is pre-seeded with realistic academic data:

| Portal Role | Username | Password | Full Name / Description |
| :--- | :--- | :--- | :--- |
| 👑 **Administrator** | `admin` | `admin123` | Dr. Rajesh Verma (Full administrative privileges) |
| 👨‍🏫 **Faculty** | `prof.sharma` | `faculty123` | Prof. Anita Sharma (Head of Computer Science) |
| 👨‍🏫 **Faculty** | `prof.gupta` | `faculty123` | Prof. Vikram Gupta (Electronics & VLSI) |
| 👨‍🎓 **Student** | `rahul.kumar` | `student123` | Rahul Kumar (CS, Sem 3, High Achiever) |
| 👨‍🎓 **Student** | `priya.sharma` | `student123` | Priya Sharma (CS, Sem 3, Top Performer) |

*(Additional accounts: `prof.singh`, `prof.patel`, `prof.reddy` with password `faculty123`; student accounts for all 25 enrolled students with password `student123`)*

---

## 🚀 Quick Start & Setup Instructions

### 1. macOS / Linux Terminal

```bash
# 1. Navigate to the project root folder
cd EduTrack_Source_Code

# 2. (Recommended) Create and activate a Python virtual environment
python3 -m venv venv
source venv/bin/activate

# 3. Install Django
pip install -r requirements.txt

# 4. Apply database migrations
python3 manage.py migrate

# 5. Start the development server
python3 manage.py runserver
```

Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** in your browser.

---

### 2. Windows (PowerShell / CMD)

#### Using Windows PowerShell:
```powershell
# 1. Navigate to the extracted folder
cd EduTrack_Source_Code

# 2. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# (If script execution policy is restricted, run: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass)

# 3. Install requirements
pip install -r requirements.txt

# 4. Run migrations
python manage.py migrate

# 5. Launch server
python manage.py runserver
```

#### Using Windows Command Prompt (cmd.exe):
```cmd
cd EduTrack_Source_Code
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open **[http://127.0.0.1:8000/](http://127.0.0.1:8000/)** in your browser.

---

### 3. Visual Studio Code (VS Code) Instructions

EduTrack includes pre-configured `.vscode/launch.json` and `.vscode/settings.json` for seamless 1-click execution:

1. **Open Folder**: Launch VS Code, click **File &rarr; Open Folder...**, and select `EduTrack_Source_Code`.
2. **Select Python Interpreter**:
   - Press `Ctrl+Shift+P` (Windows/Linux) or `Cmd+Shift+P` (macOS).
   - Type `Python: Select Interpreter` and choose your Python environment or virtual environment (`./venv`).
3. **Run via VS Code Terminal**:
   - Open terminal (`Ctrl+` `~` or **Terminal &rarr; New Terminal**).
   - Run:
     ```bash
     python manage.py runserver
     ```
4. **Run via 1-Click Debugger (F5)**:
   - Click the **Run and Debug** icon on the left sidebar (or press `F5`).
   - Select **Python: EduTrack Django**.
   - VS Code will automatically start the Django server and launch your browser!

---

## 💾 Database Seeding & Verification

EduTrack comes with a pre-populated `db.sqlite3` database. However, you can re-seed or reset realistic demo data at any time using the custom management command:

```bash
# Re-seed all demo records (Users, Profiles, Courses, Attendance, Exams, Marks)
python manage.py seed_demo_data --clear
```

### System Health Check
Verify configuration with Django's internal system check:
```bash
python manage.py check
```
*Output: `System check identified no issues (0 silenced).`*

---

## 🧪 Automated Test Suite

EduTrack includes **50 automated unit and integration tests** covering models, forms, regex validation, attendance formulas, auto-grading, view authorization, and JSON APIs.

Run the test suite:
```bash
python manage.py test --verbosity=2
```

Expected output:
```
Found 50 test(s).
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
..................................................
----------------------------------------------------------------------
Ran 50 tests in ~7.0s

OK (50/50 Tests Passed - 100% Pass Rate)
```

---

## 🏗️ Project Architecture & Directory Layout

EduTrack follows Django's clean Model-Template-View (MTV) pattern split across eight modular applications:

```
EduTrack_Source_Code/
├── manage.py                     # Django CLI command utility
├── requirements.txt              # Production dependency specifications
├── db.sqlite3                    # Pre-seeded SQLite database
├── .env.example                  # Environment configuration template
├── .gitignore                    # Version control exclusion rules
├── README.md                     # Comprehensive technical documentation
├── .vscode/                      # VS Code 1-click launch configurations
│   ├── launch.json
│   └── settings.json
├── edutrack/                     # Core Project Configuration
│   ├── settings.py               # Settings, apps, auth user model, timezone
│   ├── urls.py                   # Master URL dispatcher & favicon route
│   ├── asgi.py                   # ASGI entry point
│   └── wsgi.py                   # WSGI entry point
├── accounts/                     # Authentication & User Management
│   ├── models.py                 # CustomUser (admin, faculty, student)
│   ├── decorators.py             # RBAC decorators (@admin_required, etc.)
│   ├── forms.py                  # LoginForm
│   ├── views.py                  # Login, Logout, Profile, Error handlers
│   ├── urls.py                   # /accounts/ routes
│   └── management/commands/
│       └── seed_demo_data.py     # Custom demo data generation command
├── students/                     # Student Profile & Directory
│   ├── models.py                 # StudentProfile with regex & calculation methods
│   ├── forms.py                  # StudentRegistrationForm, StudentUpdateForm
│   ├── views.py                  # CRUD, Search, Filter, Report, CSV export
│   └── urls.py                   # /students/ routes
├── faculty/                      # Faculty Management
│   ├── models.py                 # FacultyProfile with employee ID regex
│   ├── forms.py                  # FacultyRegistrationForm, FacultyUpdateForm
│   ├── views.py                  # Faculty CRUD & details
│   └── urls.py                   # /faculty/ routes
├── subjects/                     # Course & Curriculum Catalog
│   ├── models.py                 # Subject model (M2M students, FK faculty)
│   ├── forms.py                  # SubjectForm with code regex
│   ├── views.py                  # Subject CRUD & student enrollment
│   └── urls.py                   # /subjects/ routes
├── attendance/                   # Attendance Register & Calculation
│   ├── models.py                 # AttendanceRecord with unique_together constraint
│   ├── forms.py                  # AttendanceFilterForm
│   ├── views.py                  # Daily bulk marking, reports, CSV export
│   └── urls.py                   # /attendance/ routes
├── examinations/                 # Exams, Grades & Marks
│   ├── models.py                 # Examination & Mark with auto-grading
│   ├── forms.py                  # ExaminationForm, MarkForm
│   ├── views.py                  # Bulk marks entry, rank sheets, CSV export
│   └── urls.py                   # /examinations/ routes
├── dashboard/                    # Role-Based Analytics Dashboards
│   ├── views.py                  # admin_dashboard, faculty_dashboard, student_dashboard
│   └── urls.py                   # /dashboard/ routes
├── api/                          # RESTful JSON Endpoints
│   ├── views.py                  # JSON API views with role filtering
│   └── urls.py                   # /api/ routes
├── static/                       # Static UI Assets
│   ├── css/
│   │   └── style.css             # Navy/Teal/White premium design system
│   ├── js/
│   │   ├── main.js               # Mobile navigation, dismissible alerts, search
│   │   └── charts.js             # Chart.js 4 theme & chart generators
│   └── images/
│       └── favicon.svg           # EduTrack graduation cap SVG favicon
└── templates/                    # Modular HTML5 Templates
    ├── base.html                 # Master layout with responsive sidebar
    ├── partials/                 # Reusable components (_messages, _pagination, _delete)
    ├── errors/                   # Custom 404, 403, and 500 error templates
    ├── accounts/                 # login.html, profile.html
    ├── dashboard/                # admin, faculty, and student dashboards
    ├── students/                 # list, form, detail, report templates
    ├── faculty/                  # list, form, detail templates
    ├── subjects/                 # list, form, detail templates
    ├── attendance/               # mark, report, student_attendance templates
    └── examinations/             # list, form, marks_entry, result_view templates
```

---

## 📊 RESTful JSON API & CSV Exports

### CSV Exports
- **Students Directory**: `GET /students/export/csv/`
- **Attendance Register**: `GET /attendance/export/csv/?subject=<id>`
- **Examination Results**: `GET /examinations/export/csv/?exam=<id>`

### JSON API Endpoints
All endpoints require authentication (`@login_required`) and enforce role filtering:

| Endpoint | Method | Allowed Roles | Description |
| :--- | :---: | :--- | :--- |
| `/api/students/` | `GET` | Admin | Complete list of all registered students |
| `/api/students/<id>/` | `GET` | Admin, Self | Detailed student record with GPA & attendance |
| `/api/faculty/` | `GET` | Admin | Complete list of faculty staff |
| `/api/subjects/` | `GET` | All | Course catalog with enrolled counts |
| `/api/attendance/<id>/` | `GET` | Admin, Faculty, Self | Course-by-course attendance logs & percentages |
| `/api/marks/<id>/` | `GET` | Admin, Faculty, Self | Examination scores, grades, and pass/fail status |
| `/api/dashboard/stats/` | `GET` | Admin | Total counters, department distributions, pass/fail |

---

## 🎓 B.Tech CS Viva Voce & Technical Defense Guide

Use this section to prepare for internal and external project evaluations:

### 1. What architecture does EduTrack follow?
> **Answer**: EduTrack follows Django's **Model-Template-View (MTV)** architecture (equivalent to MVC):
> - **Model**: Database definitions in `models.py` mapped through Django ORM.
> - **Template**: Presentation layer in `templates/` using Django Template Language (DTL).
> - **View**: Business logic and HTTP request handling in `views.py`.

### 2. How is Role-Based Access Control (RBAC) implemented?
> **Answer**: We extended `AbstractUser` into `CustomUser` with a `role` field (`admin`, `faculty`, `student`). Access boundaries are enforced using custom Python decorators (`@admin_required`, `@faculty_required`, `@student_required`) in `accounts/decorators.py` that wrap `@login_required` and check `request.user.role`.

### 3. What Regular Expressions (Regex) are used for data validation?
> **Answer**:
> - **Student Enrollment Number**: `^[A-Z]{2,4}\d{4,10}$` (2–4 uppercase departmental letters followed by 4–10 digits, e.g. `CS20230001`).
> - **Faculty Employee ID**: `^FAC\d{4,10}$` (Starts with `FAC` followed by 4–10 digits, e.g. `FAC20210001`).
> - **Subject Code**: `^[A-Z]{2,4}\d{3,4}$` (e.g. `CS201`).
> - **Phone Numbers**: `^\+?\d{10,15}$` (10–15 digits with optional `+` prefix).
> Validations are enforced in both Model `clean()` methods and Django Form `clean_<field>()` methods.

### 4. What is the mathematical formula for attendance percentage?
> **Answer**: Late attendance is credited as half-present (0.5 weight):
> $$\text{Attendance \%} = \frac{\text{Present} + 0.5 \times \text{Late}}{\text{Total Sessions}} \times 100$$
> Students with attendance < 75% receive warnings; students with < 60% are flagged as debarred.

### 5. How is the Cumulative GPA calculated?
> **Answer**: Weighted grade point average based on subject credits:
> - Grade mapping: $\text{A+}=10, \text{A}=9, \text{B+}=8, \text{B}=7, \text{C}=6, \text{D}=5, \text{F}=0$.
> $$\text{GPA} = \frac{\sum (\text{Subject Average Grade Point} \times \text{Subject Credits})}{\sum \text{Subject Credits}}$$

### 6. How is database integrity maintained during multi-model operations?
> **Answer**: We use Django's `transaction.atomic()` context manager. For instance, when registering a student, both the `CustomUser` account and the `StudentProfile` record are saved inside an atomic transaction. If profile creation fails, the user record is rolled back, preventing orphaned records.

### 7. What security features are built into EduTrack?
> **Answer**:
> - **CSRF Protection**: All POST forms include `{% csrf_token %}` validated by Django's `CsrfViewMiddleware`.
> - **SQL Injection Prevention**: All queries utilize parameterized ORM calls (`filter()`, `annotate()`, `aggregate()`); no raw unescaped SQL.
> - **XSS Protection**: Django Template Language autoescapes variables by default.
> - **Password Hashing**: Passwords are encrypted using PBKDF2 with SHA-256 salts.
> - **Role Boundary Checking**: Users cannot view or edit unauthorized records by guessing URLs (e.g., student A cannot inspect student B's profile).

---

## 📜 License & Academic Integrity
This project was developed for educational and academic submission purposes for the Bachelor of Technology (B.Tech) Computer Science curriculum. All components are fully open-source and modular.
