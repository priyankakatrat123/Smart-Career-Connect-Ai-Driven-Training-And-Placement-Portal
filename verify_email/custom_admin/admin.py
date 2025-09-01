# admin.py
from django.contrib import admin
from .models import User, Student, Profile
from .forms import StudentUpdateForm, ProfileUpdateForm

class StudentAdmin(admin.ModelAdmin):
    form = StudentUpdateForm
    list_display = ('name', 'email')  # Display name and email in the admin list
    search_fields = ('name', 'email')  # Enable search by name and email

class ProfileAdmin(admin.ModelAdmin):
    form = ProfileUpdateForm
    list_display = ('user', 'department', 'year', 'tenth_marks', 'twelfth_marks', 'aggregate_marks')
    search_fields = ('user__name', 'user__email')  # Enable search by user's name and email

admin.site.register(User)
admin.site.register(Student, StudentAdmin)
admin.site.register(Profile, ProfileAdmin)

from django.contrib import admin
from django.contrib import admin
from staff.models import HOD, Coordinator, Principal, TPO

admin.site.register(HOD)
admin.site.register(Coordinator)
admin.site.register(Principal)
admin.site.register(TPO)

from django.contrib import admin
from .models import StaffProfile  # ✅ Correct import

class StaffProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "role", "position")

admin.site.register(StaffProfile, StaffProfileAdmin)
