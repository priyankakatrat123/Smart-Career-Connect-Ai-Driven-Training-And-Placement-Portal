from django.contrib import admin

# Register your models here.
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User  # Only import User from accounts.models

class CustomUserAdmin(UserAdmin):
    list_display = ("username", "email", "is_student", "is_staff", "is_superuser")

admin.site.register(User, CustomUserAdmin)

