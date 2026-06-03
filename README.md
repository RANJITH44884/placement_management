# Placement Management Dashboard

A full-stack web application built using Python Django, CSS Grid variables, and Chart.js, designed to manage college recruitment drives, candidate profiles, eligibility computations, and interview schedules.

---

## Tech Stack

*   **Backend:** Python Django 6.x
*   **Frontend:** HTML5, CSS Variables (responsive with dark/light themes), JavaScript (ES6)
*   **Database:** SQLite (Development) / MySQL (Production config ready)
*   **Charts:** Chart.js (Bar graph, Pie chart, Line chart)
*   **Authentication:** Django Authentication Middleware (Role-Based)

---

## Core Roles & Features

### 1. Student Portal
*   **Registration & Login:** Secure account creation.
*   **Academic Profiles:** Input CGPA, skills, branch/department, arrears/backlog counts.
*   **Resume System:** Upload and review professional resumes (validated PDF format only).
*   **Eligibility Checker:** Live evaluation of eligible companies with status badges and skill-matching percentages.
*   **Applications:** Single-click application submission with status tracking.
*   **Interview Scheduling:** Real-time calendars displaying scheduled timings and venue locations.
*   **Notification Drawer:** Live notification counters for broadcasts and status selections.

### 2. Company Recruiter Portal
*   **Job Management:** Create placement drives (Job role, Package, Cutoff CGPA, skills criteria, Date, Venue, Description).
*   **Student Sourcing:** Search and filter candidate profile listings matching CGPA requirements.
*   **Applicant Screening:** Track applicant stages (Shortlist, Select, Reject).
*   **Updates Broadcasting:** Automated selection alerts pushed directly to student notifications.

### 3. Placement Officer (Admin) Portal
*   **Interactive Dashboards:** Analytics cards showing placement rates, total counts, and visiting companies.
*   **Analytical Graphs (Chart.js):**
    *   **Bar Graph:** Total registered vs. Placed students by branch department.
    *   **Pie Chart:** Stage distribution of submitted applications.
    *   **Line Graph:** Application counts trends per visiting company.
*   **Student CRUD Management:** Override, edit, or remove registered student profiles.
*   **Company CRUD Management:** Create, update, or remove company drives.
*   **Master Application Screening:** Review all application phases.
*   **Interview Scheduler:** Select candidates and companies to schedule dates, times, and venues.
*   **Global Broadcast System:** Broadcast announcement alerts to target audiences.

---

## Local Development Setup

Follow these steps to run the application on your computer:

### 1. Prerequisites
Ensure you have Python 3.8+ installed.

### 2. Install Dependencies
Run the command below in your project root:
```bash
pip install django pillow pymysql
```

### 3. Apply Migrations
Generate the SQLite database schema tables:
```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Default Admin Credentials
An administrator account is pre-registered in the development database:
*   **Username:** `admin`
*   **Password:** `admin123`

*(To register custom administrators, run `python manage.py createsuperuser` and choose a username and password)*

### 5. Start the Server
Launch the local web server:
```bash
python manage.py runserver
```
Open your browser and navigate to: `http://127.0.0.1:8000/`

---

## MySQL Production Configuration

To deploy on a production MySQL database:

1.  Create a database in your MySQL instance (e.g. `placement_db`).
2.  Set environment variables (or configure inside `settings.py`):
    *   `DATABASE_TYPE=mysql`
    *   `DB_NAME=placement_db`
    *   `DB_USER=your_username`
    *   `DB_PASSWORD=your_password`
    *   `DB_HOST=127.0.0.1`
    *   `DB_PORT=3306`
3.  Re-run migrations to generate tables on MySQL:
    ```bash
    python manage.py migrate
    ```

---

## Project Structure

```
placement_manager/
├── manage.py                    # Django CLI helper
├── placement_manager/           # Project settings & URL bindings
└── placements/                  # Primary logic app
    ├── decorators.py            # Custom security access control decorators
    ├── models.py                # Database models schema configuration
    ├── forms.py                 # Account signup and job details forms
    ├── context_processors.py    # Notification counts processor
    ├── tests.py                 # Automated test suite
    └── views/                   # Views module (auth_views, student_views, etc.)
```
