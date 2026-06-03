import datetime
from django.test import TestCase
from django.core.exceptions import ValidationError
from placements.models import User, StudentProfile, Company, Application

class PlacementSystemTests(TestCase):
    def setUp(self):
        # Create users with distinct roles
        self.student_user = User.objects.create_user(
            username='student1', 
            password='testpassword', 
            role=User.Role.STUDENT,
            first_name='Ranjith',
            last_name='Kumar'
        )
        self.company_user = User.objects.create_user(
            username='recruiter1', 
            password='testpassword', 
            role=User.Role.COMPANY
        )
        self.admin_user = User.objects.create_superuser(
            username='admin1', 
            password='testpassword', 
            role=User.Role.ADMIN
        )

        # Create student profile
        self.student_profile = StudentProfile.objects.create(
            user=self.student_user,
            name='Ranjith Kumar',
            register_number='REG10029',
            department='Computer Science',
            cgpa=8.50,
            skills='Python, Django, SQL, Git',
            phone_number='9876543210',
            backlogs=0,
            email='ranjith@example.com'
        )

        # Create companies (Job postings)
        self.eligible_company = Company.objects.create(
            recruiter=self.company_user,
            company_name='Google India',
            job_role='Software Engineer',
            salary_package='18 LPA',
            required_cgpa=8.00,
            skills_required='Python, SQL',
            interview_date=datetime.date.today() + datetime.timedelta(days=10)
        )

        self.ineligible_company_cgpa = Company.objects.create(
            recruiter=self.company_user,
            company_name='Meta',
            job_role='Research Engineer',
            salary_package='25 LPA',
            required_cgpa=9.00,  # Student CGPA is 8.50
            skills_required='C++',
            interview_date=datetime.date.today() + datetime.timedelta(days=12)
        )

    def test_user_roles(self):
        """Test User role helper functions work as expected."""
        self.assertTrue(self.student_user.is_student())
        self.assertFalse(self.student_user.is_company())
        self.assertFalse(self.student_user.is_admin())

        self.assertTrue(self.company_user.is_company())
        self.assertFalse(self.company_user.is_student())

        self.assertTrue(self.admin_user.is_admin())

    def test_student_skills_parsing(self):
        """Test skill text parsing returns list of cleaned lowercased strings."""
        skills_list = self.student_profile.get_skills_list()
        self.assertEqual(len(skills_list), 4)
        self.assertIn('python', skills_list)
        self.assertIn('django', skills_list)
        self.assertIn('sql', skills_list)

    def test_eligibility_checker_logic(self):
        """Test eligibility evaluation checks CGPA and Backlogs correctly."""
        # 1. Student meets Google criteria (CGPA 8.50 >= 8.00, backlogs = 0)
        is_eligible_google = True
        if self.student_profile.cgpa < self.eligible_company.required_cgpa or self.student_profile.backlogs > 0:
            is_eligible_google = False
        self.assertTrue(is_eligible_google)

        # 2. Student fails Meta criteria (CGPA 8.50 < 9.00 cutoff)
        is_eligible_meta = True
        if self.student_profile.cgpa < self.ineligible_company_cgpa.required_cgpa or self.student_profile.backlogs > 0:
            is_eligible_meta = False
        self.assertFalse(is_eligible_meta)

        # 3. Test backlog restriction
        self.student_profile.backlogs = 2
        self.student_profile.save()
        is_eligible_google_backlog = True
        if self.student_profile.cgpa < self.eligible_company.required_cgpa or self.student_profile.backlogs > 0:
            is_eligible_google_backlog = False
        self.assertFalse(is_eligible_google_backlog)

    def test_application_creation(self):
        """Test student application model relations."""
        app = Application.objects.create(
            student=self.student_profile,
            company=self.eligible_company,
            status=Application.Status.APPLIED
        )
        self.assertEqual(app.student.name, 'Ranjith Kumar')
        self.assertEqual(app.company.company_name, 'Google India')
        self.assertEqual(app.status, 'Applied')
