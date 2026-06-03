from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User, StudentProfile, Company

class StudentRegistrationForm(UserCreationForm):
    name = forms.CharField(max_length=150, required=True, label="Full Name")
    email = forms.EmailField(required=True, label="Email Address")
    register_number = forms.CharField(max_length=50, required=True, label="Register Number")
    department = forms.CharField(max_length=100, required=True, label="Department/Branch")
    cgpa = forms.DecimalField(max_digits=4, decimal_places=2, required=True, min_value=0.0, max_value=10.0, label="CGPA")
    skills = forms.CharField(
        widget=forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g. Python, Java, Django, SQL'}),
        help_text="Comma-separated values",
        required=True
    )
    phone_number = forms.CharField(max_length=20, required=True, label="Phone Number")
    backlogs = forms.IntegerField(min_value=0, initial=0, required=True, label="Arrears/Backlogs Count")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                name=self.cleaned_data['name'],
                email=self.cleaned_data['email'],
                register_number=self.cleaned_data['register_number'],
                department=self.cleaned_data['department'],
                cgpa=self.cleaned_data['cgpa'],
                skills=self.cleaned_data['skills'],
                phone_number=self.cleaned_data['phone_number'],
                backlogs=self.cleaned_data['backlogs']
            )
        return user

class CompanyRegistrationForm(UserCreationForm):
    company_name = forms.CharField(max_length=150, required=True, label="Company Name")
    email = forms.EmailField(required=True, label="Official Email")

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email',)

    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.COMPANY
        if commit:
            user.save()
            # Recruiter user created
        return user

class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = StudentProfile
        fields = ['name', 'register_number', 'department', 'cgpa', 'skills', 'backlogs', 'phone_number', 'profile_picture', 'resume']
        widgets = {
            'skills': forms.Textarea(attrs={'rows': 3, 'placeholder': 'e.g. Python, SQL, Git, HTML, CSS'}),
        }

class CompanyJobForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = [
            'company_name', 'job_role', 'salary_package', 
            'required_cgpa', 'skills_required', 'job_description', 
            'interview_date', 'interview_time', 'venue'
        ]
        widgets = {
            'interview_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'interview_time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'job_description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Describe job description and roles...'}),
            'skills_required': forms.Textarea(attrs={'rows': 2, 'placeholder': 'e.g. Python, Django, SQL'}),
        }
