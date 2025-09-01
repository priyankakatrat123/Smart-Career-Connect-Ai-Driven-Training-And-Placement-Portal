from django import forms
from .models import User, Student, Profile


class UserUpdateForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['email', 'is_active', 'is_staff']


class StudentUpdateForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['name', 'email']


class ProfileUpdateForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = [
            'profile_image', 'department', 'year', 'tenth_marks', 'twelfth_marks',
            'aggregate_marks', 'skills', 'resume'
        ]


class StudentForm(forms.ModelForm):
    department = forms.ChoiceField(
        choices=[
            ('CS', 'CS'),
            ('EC', 'EC'),
            ('ME', 'ME'),
            ('AIDS', 'AIDS'),
        ],
        label="Department"
    )
    year = forms.ChoiceField(  # Fixed from `Year` to `year`
        choices=[
            ('FE', 'FE'),
            ('SE', 'SE'),
            ('TE', 'TE'),
            ('BE', 'BE'),
        ],
        label="Year"
    )
    resume = forms.FileField(
        required=False,
        label="Upload Resume",
        widget=forms.ClearableFileInput(attrs={'accept': '.pdf'}),
    )

    class Meta:
        model = Student
        fields = ['name', 'email']

    def save(self, commit=True):
        # Save Student instance
        student = super().save(commit=commit)
        department = self.cleaned_data.get('department')
        year = self.cleaned_data.get('year')
        resume = self.cleaned_data.get('resume')

        if commit:
            # Create or update Profile instance
            profile, created = Profile.objects.get_or_create(student=student)
            profile.department = department
            profile.year = year
            if resume:
                profile.resume = resume
            profile.save()

        return student

from django import forms
from staff.models import Company

class CompanyForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'eligibility', 'salary', 'location', 'last_date_to_apply']

from django import forms
from django.contrib.auth import get_user_model
from .models import StaffProfile

User = get_user_model()
class StaffRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=StaffProfile.ROLE_CHOICES)
    department = forms.CharField(max_length=100, required=False)  # Required only for HOD/Coordinator

    class Meta:
        model = User
        fields = ['email', 'password']

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get("role")
        department = cleaned_data.get("department")

        # Make department mandatory for HOD and Coordinator
        if role in ["hod", "coordinator"] and not department:
            self.add_error("department", "Department is required for HOD and Coordinator.")

        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password'])  # Hash the password
        
        # 💡 Ensure username is generated from email
        user.username = self.cleaned_data['email'].split('@')[0]  

        user.is_staff = True  # Mark as staff
        if commit:
            user.save()
            StaffProfile.objects.create(
                user=user,
                role=self.cleaned_data['role'],
                department=self.cleaned_data.get('department', ''),  # Store department if applicable
            )
        return user
