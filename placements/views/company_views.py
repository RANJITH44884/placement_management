from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from placements.decorators import company_required
from placements.models import Company, Application, StudentProfile, Notification, PlacementStatus
from placements.forms import CompanyJobForm

@login_required
@company_required
def company_dashboard(request):
    companies = Company.objects.filter(recruiter=request.user).order_by('-created_at')
    applications = Application.objects.filter(company__recruiter=request.user).order_by('-applied_at')
    
    total_openings = companies.count()
    total_applications = applications.count()
    shortlisted = applications.filter(status=Application.Status.SHORTLISTED).count()
    selected = applications.filter(status=Application.Status.SELECTED).count()
    
    context = {
        'companies': companies,
        'recent_applications': applications[:5],
        'total_openings': total_openings,
        'total_applications': total_applications,
        'shortlisted_count': shortlisted,
        'selected_count': selected,
    }
    return render(request, 'company/dashboard.html', context)

@login_required
@company_required
def company_post_job(request):
    if request.method == 'POST':
        form = CompanyJobForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            
            # Send Notification to all eligible students
            students = StudentProfile.objects.filter(cgpa__gte=job.required_cgpa, backlogs=0)
            for student in students:
                Notification.objects.create(
                    user=student.user,
                    message=f"New recruitment drive! {job.company_name} is visiting for {job.job_role}. Package: {job.salary_package}. Apply now!"
                )
                
            messages.success(request, f"Job opening for {job.company_name} posted successfully!")
            return redirect('company_dashboard')
        else:
            messages.error(request, "Failed to post job. Please review the form fields.")
    else:
        form = CompanyJobForm()
    return render(request, 'company/post_job.html', {'form': form})

@login_required
@company_required
def company_applications(request):
    applications = Application.objects.filter(company__recruiter=request.user).order_by('-applied_at')
    return render(request, 'company/applications.html', {'applications': applications})

@login_required
@company_required
def company_update_status(request, application_id, status_choice):
    app = get_object_or_404(Application, id=application_id, company__recruiter=request.user)
    
    # Validate and set status
    valid_statuses = [choice[0] for choice in Application.Status.choices]
    if status_choice not in valid_statuses:
        messages.error(request, "Invalid status modification.")
        return redirect('company_applications')
        
    app.status = status_choice
    app.save()
    
    # Handle selection or rejection updates
    if status_choice == Application.Status.SELECTED:
        # Save to PlacementStatus model
        PlacementStatus.objects.update_or_create(
            student=app.student,
            company=app.company,
            defaults={'result': PlacementStatus.Result.SELECTED}
        )
        Notification.objects.create(
            user=app.student.user,
            message=f"🎉 Congratulations! You have been SELECTED by {app.company.company_name} for the position of {app.company.job_role}!"
        )
    elif status_choice == Application.Status.SHORTLISTED:
        Notification.objects.create(
            user=app.student.user,
            message=f"📢 Good news! You have been SHORTLISTED by {app.company.company_name} for {app.company.job_role}. Check your interview schedule soon."
        )
    elif status_choice == Application.Status.REJECTED:
        # Delete placement if existed
        PlacementStatus.objects.filter(student=app.student, company=app.company).delete()
        Notification.objects.create(
            user=app.student.user,
            message=f"Update: Your application for {app.company.company_name} ({app.company.job_role}) has been updated. Result: Not Selected."
        )
        
    messages.success(request, f"Updated {app.student.name}'s status to {status_choice}.")
    return redirect('company_applications')

@login_required
@company_required
def company_eligible_students(request, company_id):
    company = get_object_or_404(Company, id=company_id, recruiter=request.user)
    
    # Filter using DB criteria
    eligible_students = StudentProfile.objects.filter(
        cgpa__gte=company.required_cgpa,
        backlogs=0
    )
    
    context = {
        'company': company,
        'students': eligible_students
    }
    return render(request, 'company/eligible_students.html', context)
