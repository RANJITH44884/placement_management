from django.urls import path
from placements.views import auth_views, student_views, company_views, admin_views

urlpatterns = [
    # Auth Routes
    path('', auth_views.login_view, name='login'),
    path('login/', auth_views.login_view, name='login'),
    path('register/student/', auth_views.register_student_view, name='register_student'),
    path('register/company/', auth_views.register_company_view, name='register_company'),
    path('logout/', auth_views.logout_view, name='logout'),
    path('redirect/', auth_views.login_redirect, name='login_redirect'),
    path('forgot-password/', auth_views.forgot_password_view, name='forgot_password'),

    # Student Routes
    path('student/dashboard/', student_views.student_dashboard, name='student_dashboard'),
    path('student/profile/', student_views.student_profile_view, name='student_profile'),
    path('student/companies/', student_views.student_companies_view, name='student_companies'),
    path('student/apply/<int:company_id>/', student_views.student_apply_view, name='student_apply'),
    path('student/interviews/', student_views.student_interviews_view, name='student_interviews'),
    path('student/notifications/', student_views.student_notifications_view, name='student_notifications'),

    # Company Routes
    path('company/dashboard/', company_views.company_dashboard, name='company_dashboard'),
    path('company/post-job/', company_views.company_post_job, name='company_post_job'),
    path('company/applications/', company_views.company_applications, name='company_applications'),
    path('company/applications/status/<int:application_id>/<str:status_choice>/', company_views.company_update_status, name='company_update_status'),
    path('company/eligible-students/<int:company_id>/', company_views.company_eligible_students, name='company_eligible_students'),

    # Admin Routes
    path('placement-cell/dashboard/', admin_views.admin_dashboard, name='admin_dashboard'),
    path('placement-cell/students/', admin_views.admin_students_list, name='admin_students'),
    path('placement-cell/students/edit/<int:student_id>/', admin_views.admin_student_edit, name='admin_student_edit'),
    path('placement-cell/students/delete/<int:student_id>/', admin_views.admin_student_delete, name='admin_student_delete'),
    path('placement-cell/companies/', admin_views.admin_companies_list, name='admin_companies'),
    path('placement-cell/companies/add/', admin_views.admin_company_add, name='admin_company_add'),
    path('placement-cell/companies/edit/<int:company_id>/', admin_views.admin_company_edit, name='admin_company_edit'),
    path('placement-cell/companies/delete/<int:company_id>/', admin_views.admin_company_delete, name='admin_company_delete'),
    path('placement-cell/applications/', admin_views.admin_applications_list, name='admin_applications'),
    path('placement-cell/applications/status/<int:application_id>/<str:status_choice>/', admin_views.admin_update_status, name='admin_update_status'),
    path('placement-cell/interviews/', admin_views.admin_interviews_list, name='admin_interviews'),
    path('placement-cell/statistics/', admin_views.admin_statistics_view, name='admin_statistics'),
    path('placement-cell/notifications/', admin_views.admin_notifications_view, name='admin_notifications'),
]


