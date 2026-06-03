from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, StudentProfile, Company, Application, InterviewSchedule, PlacementStatus, Notification

class CustomUserAdmin(UserAdmin):
    model = User
    fieldsets = UserAdmin.fieldsets + (
        ('Role Configuration', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role Configuration', {'fields': ('role',)}),
    )
    list_display = ['username', 'email', 'role', 'is_staff', 'is_superuser']
    list_filter = ['role', 'is_staff', 'is_superuser']

class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ['name', 'register_number', 'department', 'cgpa', 'backlogs']
    search_fields = ['name', 'register_number', 'department']
    list_filter = ['department', 'backlogs']

class CompanyAdmin(admin.ModelAdmin):
    list_display = ['company_name', 'job_role', 'salary_package', 'required_cgpa', 'interview_date']
    search_fields = ['company_name', 'job_role']
    list_filter = ['required_cgpa', 'interview_date']

class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['student', 'company', 'status', 'applied_at']
    search_fields = ['student__name', 'company__company_name']
    list_filter = ['status', 'applied_at']

class InterviewScheduleAdmin(admin.ModelAdmin):
    list_display = ['student', 'company', 'date', 'time', 'venue', 'status']
    search_fields = ['student__name', 'company__company_name', 'venue']
    list_filter = ['status', 'date']

class PlacementStatusAdmin(admin.ModelAdmin):
    list_display = ['student', 'company', 'result', 'updated_at']
    search_fields = ['student__name', 'company__company_name']
    list_filter = ['result']

class NotificationAdmin(admin.ModelAdmin):
    list_display = ['user', 'message', 'is_read', 'created_at']
    search_fields = ['user__username', 'message']
    list_filter = ['is_read', 'created_at']

admin.site.register(User, CustomUserAdmin)
admin.site.register(StudentProfile, StudentProfileAdmin)
admin.site.register(Company, CompanyAdmin)
admin.site.register(Application, ApplicationAdmin)
admin.site.register(InterviewSchedule, InterviewScheduleAdmin)
admin.site.register(PlacementStatus, PlacementStatusAdmin)
admin.site.register(Notification, NotificationAdmin)
