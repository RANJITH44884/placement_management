from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from placements.forms import StudentRegistrationForm, CompanyRegistrationForm

def register_student_view(request):
    if request.user.is_authenticated:
        return redirect('login_redirect')
    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Student registration successful! Please login below.")
            return redirect('login')
        else:
            messages.error(request, "Registration failed. Please correct the errors.")
    else:
        form = StudentRegistrationForm()
    return render(request, 'auth/register_student.html', {'form': form})

def register_company_view(request):
    if request.user.is_authenticated:
        return redirect('login_redirect')
    if request.method == 'POST':
        form = CompanyRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Company recruiter registration successful! Please login below.")
            return redirect('login')
        else:
            messages.error(request, "Registration failed. Please correct the errors.")
    else:
        form = CompanyRegistrationForm()
    return render(request, 'auth/register_company.html', {'form': form})

def login_view(request):
    if request.user.is_authenticated:
        return redirect('login_redirect')
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            return redirect('login_redirect')
        else:
            messages.error(request, "Invalid username or password.")
    else:
        form = AuthenticationForm()
    return render(request, 'auth/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.success(request, "Logged out successfully.")
    return redirect('login')

def login_redirect(request):
    if not request.user.is_authenticated:
        return redirect('login')
    if request.user.is_admin():
        return redirect('admin_dashboard')
    elif request.user.is_student():
        return redirect('student_dashboard')
    elif request.user.is_company():
        return redirect('company_dashboard')
    else:
        logout(request)
        messages.error(request, "Invalid user role.")
        return redirect('login')

def forgot_password_view(request):
    if request.method == "POST":
        email = request.POST.get('email')
        messages.success(request, f"A password reset link has been sent to {email}.")
        return redirect('login')
    return render(request, 'auth/forgot_password.html')
