from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from placements.decorators import student_required
from placements.models import StudentProfile, Company, Application, InterviewSchedule, Notification, PlacementStatus
from placements.forms import StudentProfileForm

@login_required
@student_required
def student_dashboard(request):
    student = request.user.student_profile
    applications = student.applications.all()
    interviews = student.interviews.filter(status='Scheduled').order_by('date', 'time')
    
    # Calculate profile completion percentage (based on fields filled)
    fields = [student.name, student.register_number, student.department, student.cgpa, student.skills, student.phone_number, student.resume, student.profile_picture]
    filled_fields = sum(1 for field in fields if field)
    profile_completion = int((filled_fields / len(fields)) * 100)
    
    # Placement status check
    is_placed = student.placement_status.filter(result='Selected').exists() or student.applications.filter(status='Selected').exists()
    placed_company = None
    if is_placed:
        placement = student.placement_status.filter(result='Selected').first()
        if placement:
            placed_company = placement.company.company_name
        else:
            app = student.applications.filter(status='Selected').first()
            if app:
                placed_company = app.company.company_name

    context = {
        'student': student,
        'applications_count': applications.count(),
        'interviews_count': interviews.count(),
        'profile_completion': profile_completion,
        'is_placed': is_placed,
        'placed_company': placed_company,
        'applications': applications[:5],
        'interviews': interviews[:3],
    }
    return render(request, 'student/dashboard.html', context)

@login_required
@student_required
def student_profile_view(request):
    student = request.user.student_profile
    if request.method == 'POST':
        form = StudentProfileForm(request.POST, request.FILES, instance=student)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated successfully!")
            return redirect('student_profile')
        else:
            messages.error(request, "Failed to update profile. Please check the inputs.")
    else:
        form = StudentProfileForm(instance=student)
    return render(request, 'student/profile.html', {'form': form, 'student': student})

@login_required
@student_required
def student_companies_view(request):
    student = request.user.student_profile
    companies = Company.objects.all().order_by('-created_at')
    
    # Run eligibility checker on all companies dynamically
    company_list = []
    student_skills = student.get_skills_list()
    
    for company in companies:
        reasons = []
        is_eligible = True
        
        # Criteria 1: CGPA
        if student.cgpa < company.required_cgpa:
            is_eligible = False
            reasons.append(f"CGPA: Required {company.required_cgpa}, you have {student.cgpa}")
        
        # Criteria 2: Backlogs
        if student.backlogs > 0:
            is_eligible = False
            reasons.append(f"Arrears/Backlogs: Has {student.backlogs} active backlogs (0 required)")
            
        # Skills match calculation
        company_skills = company.get_skills_required_list()
        matching_skills = set(student_skills).intersection(set(company_skills))
        skill_match_percent = int((len(matching_skills) / len(company_skills)) * 100) if company_skills else 100
        
        already_applied = Application.objects.filter(student=student, company=company).exists()
        application_status = None
        if already_applied:
            application_status = Application.objects.get(student=student, company=company).status

        company_list.append({
            'company': company,
            'is_eligible': is_eligible,
            'reasons': reasons,
            'skill_match_percent': skill_match_percent,
            'already_applied': already_applied,
            'application_status': application_status
        })

    context = {
        'student': student,
        'company_list': company_list
    }
    return render(request, 'student/companies.html', context)

@login_required
@student_required
def student_apply_view(request, company_id):
    student = request.user.student_profile
    company = get_object_or_404(Company, id=company_id)
    
    # Double check eligibility
    if student.cgpa < company.required_cgpa or student.backlogs > 0:
        messages.error(request, f"You are not eligible to apply for {company.company_name}.")
        return redirect('student_companies')
        
    # Check if already applied
    if Application.objects.filter(student=student, company=company).exists():
        messages.warning(request, f"You have already applied for {company.company_name}.")
        return redirect('student_companies')
        
    # Create Application
    Application.objects.create(student=student, company=company, status=Application.Status.APPLIED)
    
    # Notify student
    Notification.objects.create(
        user=request.user,
        message=f"You successfully applied for the position of {company.job_role} at {company.company_name}!"
    )
    
    # Notify admins/recruiters if any
    if company.recruiter:
        Notification.objects.create(
            user=company.recruiter,
            message=f"New application received from {student.name} for {company.job_role}."
        )
        
    messages.success(request, f"Successfully applied for {company.company_name}!")
    return redirect('student_companies')

@login_required
@student_required
def student_interviews_view(request):
    student = request.user.student_profile
    interviews = student.interviews.all().order_by('date', 'time')
    return render(request, 'student/interviews.html', {'interviews': interviews, 'student': student})

@login_required
@student_required
def student_notifications_view(request):
    # Retrieve all notifications, display them, then mark them all as read.
    notifications = Notification.objects.filter(user=request.user)
    # Mark as read
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    return render(request, 'student/notifications.html', {'notifications': notifications})
