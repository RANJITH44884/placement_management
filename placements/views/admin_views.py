import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Count, Q
from django.contrib.auth.decorators import login_required
from placements.decorators import admin_required
from placements.models import User, StudentProfile, Company, Application, InterviewSchedule, Notification, PlacementStatus
from placements.forms import StudentProfileForm, CompanyJobForm

@login_required
@admin_required
def admin_dashboard(request):
    total_students = StudentProfile.objects.count()
    # Placement logic: students with a status of 'Selected' in applications or placement status
    placed_student_ids = Application.objects.filter(status=Application.Status.SELECTED).values_list('student_id', flat=True).distinct()
    placed_students_count = StudentProfile.objects.filter(id__in=placed_student_ids).count()
    
    eligible_students_count = StudentProfile.objects.filter(cgpa__gte=7.0, backlogs=0).count()
    non_placed_students_count = total_students - placed_students_count
    
    placement_percentage = 0
    if total_students > 0:
        placement_percentage = round((placed_students_count / total_students) * 100, 2)
        
    companies_count = Company.objects.count()
    
    # 1. Department-wise Placement Analysis (for Bar Chart)
    departments = StudentProfile.objects.values_list('department', flat=True).distinct()
    dept_labels = []
    dept_total = []
    dept_placed = []
    
    for dept in departments:
        if dept:
            dept_labels.append(dept)
            total_in_dept = StudentProfile.objects.filter(department=dept).count()
            placed_in_dept = StudentProfile.objects.filter(department=dept, id__in=placed_student_ids).count()
            dept_total.append(total_in_dept)
            dept_placed.append(placed_in_dept)
            
    # 2. Application Status Distribution (for Pie Chart)
    status_counts = Application.objects.values('status').annotate(count=Count('id'))
    status_labels = []
    status_data = []
    for sc in status_counts:
        status_labels.append(sc['status'])
        status_data.append(sc['count'])
        
    # 3. Monthly application counts (for Line Chart) - fallback mock values if database is empty
    # We will compute the actual application count over recent job postings
    recent_jobs = Company.objects.all().order_by('-created_at')[:6]
    job_labels = [job.company_name[:10] for job in recent_jobs]
    job_app_counts = [job.applications.count() for job in recent_jobs]

    context = {
        'total_students': total_students,
        'placed_students': placed_students_count,
        'eligible_students': eligible_students_count,
        'non_placed_students': non_placed_students_count,
        'placement_percentage': placement_percentage,
        'companies_visiting': companies_count,
        
        # JSON-serialized data for Chart.js
        'dept_labels_json': json.dumps(dept_labels),
        'dept_total_json': json.dumps(dept_total),
        'dept_placed_json': json.dumps(dept_placed),
        
        'status_labels_json': json.dumps(status_labels),
        'status_data_json': json.dumps(status_data),
        
        'job_labels_json': json.dumps(job_labels[::-1]),  # Chronological order
        'job_app_counts_json': json.dumps(job_app_counts[::-1]),
        
        'recent_companies': Company.objects.all().order_by('-created_at')[:5],
        'recent_interviews': InterviewSchedule.objects.all().order_by('-date', '-time')[:5],
    }
    return render(request, 'admin/dashboard.html', context)

# Student Management CRUD
@login_required
@admin_required
def admin_students_list(request):
    students = StudentProfile.objects.all()
    return render(request, 'admin/students.html', {'students': students})

@login_required
@admin_required
def admin_student_edit(request, student_id):
    student = get_object_or_404(StudentProfile, id=student_id)
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, f"Student {student.name} updated successfully.")
            return redirect('admin_students')
    else:
        form = StudentProfileForm(instance=student)
    return render(request, 'admin/student_edit.html', {'form': form, 'student': student})

@login_required
@admin_required
def admin_student_delete(request, student_id):
    student = get_object_or_404(StudentProfile, id=student_id)
    user = student.user
    student.delete()
    user.delete() # clean up standard user account as well
    messages.success(request, "Student account deleted successfully.")
    return redirect('admin_students')


# Company Management CRUD
@login_required
@admin_required
def admin_companies_list(request):
    companies = Company.objects.all().order_by('-created_at')
    return render(request, 'admin/companies.html', {'companies': companies})

@login_required
@admin_required
def admin_company_add(request):
    if request.method == 'POST':
        form = CompanyJobForm(request.POST)
        if form.is_valid():
            company = form.save()
            
            # Broadcast to eligible students
            students = StudentProfile.objects.filter(cgpa__gte=company.required_cgpa, backlogs=0)
            for student in students:
                Notification.objects.create(
                    user=student.user,
                    message=f"New recruitment drive added: {company.company_name} is hiring for {company.job_role}. Package: {company.salary_package}."
                )
                
            messages.success(request, f"Company {company.company_name} added successfully!")
            return redirect('admin_companies')
    else:
        form = CompanyJobForm()
    return render(request, 'admin/company_add.html', {'form': form})

@login_required
@admin_required
def admin_company_edit(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    if request.method == 'POST':
        form = CompanyJobForm(request.POST, instance=company)
        if form.is_valid():
            form.save()
            messages.success(request, f"Company {company.company_name} updated successfully.")
            return redirect('admin_companies')
    else:
        form = CompanyJobForm(instance=company)
    return render(request, 'admin/company_edit.html', {'form': form, 'company': company})

@login_required
@admin_required
def admin_company_delete(request, company_id):
    company = get_object_or_404(Company, id=company_id)
    company.delete()
    messages.success(request, "Company listing deleted successfully.")
    return redirect('admin_companies')


# Applications Management
@login_required
@admin_required
def admin_applications_list(request):
    applications = Application.objects.all().order_by('-applied_at')
    return render(request, 'admin/applications.html', {'applications': applications})

@login_required
@admin_required
def admin_update_status(request, application_id, status_choice):
    app = get_object_or_404(Application, id=application_id)
    app.status = status_choice
    app.save()
    
    # Selection logic mapping
    if status_choice == Application.Status.SELECTED:
        PlacementStatus.objects.update_or_create(
            student=app.student,
            company=app.company,
            defaults={'result': PlacementStatus.Result.SELECTED}
        )
        Notification.objects.create(
            user=app.student.user,
            message=f"🎉 Congratulations! Placement Cell has approved your selection in {app.company.company_name} as {app.company.job_role}!"
        )
    elif status_choice == Application.Status.SHORTLISTED:
        Notification.objects.create(
            user=app.student.user,
            message=f"📢 Placement Update: You have been shortlisted by {app.company.company_name}."
        )
    elif status_choice == Application.Status.REJECTED:
        PlacementStatus.objects.filter(student=app.student, company=app.company).delete()
        Notification.objects.create(
            user=app.student.user,
            message=f"Placement Update: Your application for {app.company.company_name} has been rejected."
        )
        
    messages.success(request, f"Updated application status for {app.student.name} to {status_choice}.")
    return redirect('admin_applications')


# Interview Scheduler
@login_required
@admin_required
def admin_interviews_list(request):
    interviews = InterviewSchedule.objects.all().order_by('-date', '-time')
    
    if request.method == 'POST':
        # Retrieve form parameters
        student_id = request.POST.get('student')
        company_id = request.POST.get('company')
        date = request.POST.get('date')
        time = request.POST.get('time')
        venue = request.POST.get('venue')
        
        student = get_object_or_404(StudentProfile, id=student_id)
        company = get_object_or_404(Company, id=company_id)
        
        # Create Interview schedule
        InterviewSchedule.objects.create(
            student=student,
            company=company,
            date=date,
            time=time,
            venue=venue,
            status=InterviewSchedule.Status.SCHEDULED
        )
        
        # Notify student
        Notification.objects.create(
            user=student.user,
            message=f"📅 Interview Scheduled! Company: {company.company_name}, Date: {date}, Time: {time}, Venue: {venue}. Prepare well!"
        )
        
        # Set application status to Shortlisted automatically
        Application.objects.filter(student=student, company=company).update(status=Application.Status.SHORTLISTED)
        
        messages.success(request, f"Interview scheduled for {student.name} with {company.company_name} successfully!")
        return redirect('admin_interviews')
        
    students = StudentProfile.objects.all()
    companies = Company.objects.all()
    context = {
        'interviews': interviews,
        'students': students,
        'companies': companies
    }
    return render(request, 'admin/interviews.html', context)


# Statistics / Placement analysis page
@login_required
@admin_required
def admin_statistics_view(request):
    # Retrieve statistical numbers for detail display
    total_students = StudentProfile.objects.count()
    placed_student_ids = Application.objects.filter(status=Application.Status.SELECTED).values_list('student_id', flat=True).distinct()
    placed_students_count = StudentProfile.objects.filter(id__in=placed_student_ids).count()
    
    # Detailed branch reports
    branch_reports = []
    departments = StudentProfile.objects.values_list('department', flat=True).distinct()
    for dept in departments:
        if dept:
            total = StudentProfile.objects.filter(department=dept).count()
            placed = StudentProfile.objects.filter(department=dept, id__in=placed_student_ids).count()
            pct = round((placed / total) * 100, 2) if total > 0 else 0
            branch_reports.append({
                'department': dept,
                'total': total,
                'placed': placed,
                'percentage': pct
            })
            
    context = {
        'total_students': total_students,
        'placed_students': placed_students_count,
        'branch_reports': branch_reports,
    }
    return render(request, 'admin/statistics.html', context)


# Admin Notification Broadcaster
@login_required
@admin_required
def admin_notifications_view(request):
    if request.method == 'POST':
        message = request.POST.get('message')
        target = request.POST.get('target') # all, students, companies
        
        if not message:
            messages.error(request, "Message content cannot be blank.")
            return redirect('admin_notifications')
            
        users_notified = 0
        if target == 'students':
            users = User.objects.filter(role=User.Role.STUDENT)
        elif target == 'companies':
            users = User.objects.filter(role=User.Role.COMPANY)
        else: # 'all'
            users = User.objects.all()
            
        for user in users:
            Notification.objects.create(user=user, message=f"📢 Announcement from Placement Cell: {message}")
            users_notified += 1
            
        messages.success(request, f"Broadcast sent successfully! Notified {users_notified} user(s).")
        return redirect('admin_dashboard')
        
    return render(request, 'admin/notifications.html')
