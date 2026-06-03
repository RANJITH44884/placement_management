from django.shortcuts import redirect
from django.contrib import messages

def student_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_student():
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, "Access Denied: Student account required.")
                return redirect('login_redirect')
        messages.error(request, "Please login as a Student to access this page.")
        return redirect('login')
    return wrapper

def company_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_company():
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, "Access Denied: Company account required.")
                return redirect('login_redirect')
        messages.error(request, "Please login as a Company to access this page.")
        return redirect('login')
    return wrapper

def admin_required(view_func):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            if request.user.is_admin():
                return view_func(request, *args, **kwargs)
            else:
                messages.error(request, "Access Denied: Admin account required.")
                return redirect('login_redirect')
        messages.error(request, "Please login as an Admin to access this page.")
        return redirect('login')
    return wrapper
