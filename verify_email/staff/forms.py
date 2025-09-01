from django import forms  
from django.contrib.auth.hashers import make_password
from django import forms
from .models import Company

class JobForm(forms.ModelForm):
    class Meta:
        model = Company
        fields = ['name', 'job_title', 'description', 'location', 'salary', 'last_date_to_apply', 'eligibility', 'apply_link', 'pdf']

from django import forms
from django.contrib.auth.models import User
from .models import HOD, Coordinator, Principal, TPO

class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

class HODRegistrationForm(forms.ModelForm):
    class Meta:
        model = HOD
        fields = ['department']

class CoordinatorRegistrationForm(forms.ModelForm):
    class Meta:
        model = Coordinator
        fields = ['department']

class PrincipalRegistrationForm(forms.ModelForm):
    class Meta:
        model = Principal
        fields = []

class TPORegistrationForm(forms.ModelForm):
    class Meta:
        model = TPO
        fields = []

