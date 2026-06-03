import os
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError

def validate_pdf(value):
    ext = os.path.splitext(value.name)[1]
    if ext.lower() != '.pdf':
        raise ValidationError('Only PDF files are allowed for resumes.')

class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin / Placement Officer'
        STUDENT = 'STUDENT', 'Student'
        COMPANY = 'COMPANY', 'Company Recruiter'

    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.STUDENT
    )

    def is_admin(self):
        return self.role == self.Role.ADMIN or self.is_superuser

    def is_student(self):
        return self.role == self.Role.STUDENT

    def is_company(self):
        return self.role == self.Role.COMPANY

class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    name = models.CharField(max_length=150)
    register_number = models.CharField(max_length=50, unique=True)
    department = models.CharField(max_length=100)
    cgpa = models.DecimalField(max_digits=4, decimal_places=2)
    skills = models.TextField(help_text="Comma-separated list of skills (e.g. Python, Java, SQL)")
    resume = models.FileField(upload_to='resumes/', validators=[validate_pdf], blank=True, null=True)
    backlogs = models.IntegerField(default=0)
    email = models.EmailField()
    phone_number = models.CharField(max_length=20)
    profile_picture = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.register_number})"

    def get_skills_list(self):
        if not self.skills:
            return []
        return [skill.strip().lower() for skill in self.skills.split(',') if skill.strip()]

class Company(models.Model):
    # Relates to the Recruiter User account who posted this
    recruiter = models.ForeignKey(User, on_delete=models.CASCADE, related_name='companies', null=True, blank=True)
    company_name = models.CharField(max_length=150)
    job_role = models.CharField(max_length=100, default="Software Developer")
    salary_package = models.CharField(max_length=50, help_text="e.g. 10 LPA")
    required_cgpa = models.DecimalField(max_digits=4, decimal_places=2, default=7.00)
    skills_required = models.TextField(help_text="Comma-separated list of skills required")
    job_description = models.TextField(default="")
    interview_date = models.DateField()
    interview_time = models.TimeField(default="10:00:00")
    venue = models.CharField(max_length=255, default="College Campus")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.company_name} - {self.job_role}"

    def get_skills_required_list(self):
        if not self.skills_required:
            return []
        return [skill.strip().lower() for skill in self.skills_required.split(',') if skill.strip()]

class Application(models.Model):
    class Status(models.TextChoices):
        APPLIED = 'Applied', 'Applied'
        SHORTLISTED = 'Shortlisted', 'Shortlisted'
        REJECTED = 'Rejected', 'Rejected'
        SELECTED = 'Selected', 'Selected'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='applications')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='applications')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.APPLIED)
    applied_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'company')

    def __str__(self):
        return f"{self.student.name} -> {self.company.company_name} ({self.status})"

class InterviewSchedule(models.Model):
    class Status(models.TextChoices):
        SCHEDULED = 'Scheduled', 'Scheduled'
        COMPLETED = 'Completed', 'Completed'
        CANCELLED = 'Cancelled', 'Cancelled'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='interviews')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='interviews')
    date = models.DateField()
    time = models.TimeField()
    venue = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SCHEDULED)

    def __str__(self):
        return f"{self.student.name} - {self.company.company_name} on {self.date}"

class PlacementStatus(models.Model):
    class Result(models.TextChoices):
        SELECTED = 'Selected', 'Selected'
        REJECTED = 'Rejected', 'Rejected'

    student = models.ForeignKey(StudentProfile, on_delete=models.CASCADE, related_name='placement_status')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='placement_status')
    result = models.CharField(max_length=20, choices=Result.choices, default=Result.SELECTED)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Placement Statuses"

    def __str__(self):
        return f"{self.student.name} - {self.company.company_name} ({self.result})"

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Notification for {self.user.username}: {self.message[:30]}"
