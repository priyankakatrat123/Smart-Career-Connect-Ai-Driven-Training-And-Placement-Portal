# models.py
from django.db import models
from django.contrib.auth.models import AbstractUser

# User model: Extending from AbstractUser to customize User model
from django.contrib.auth.models import AbstractUser

from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    # Add custom fields or override default ones
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='custom_admin_user_set',
        blank=True,
    )
    
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='custom_admin_user_permissions_set',
        blank=True,
    )

    def save(self, *args, **kwargs):
        # Create profile when user is saved
        if self.pk is None:
            super().save(*args, **kwargs)
            Profile.objects.create(user=self)  # Automatically create Profile
        else:
            super().save(*args, **kwargs)



# Student model: Stores basic information like name and email
class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)  # One-to-one relationship with User
    name = models.CharField(max_length=255)
    email = models.EmailField()

    def __str__(self):
        return self.name

# Profile model: Stores additional student information like marks, skills, etc.
class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")  # One-to-one with User
    department = models.CharField(max_length=255)
    year = models.CharField(max_length=20)
    tenth_marks = models.FloatField()
    twelfth_marks = models.FloatField()
    aggregate_marks = models.FloatField()
    skills = models.TextField()
    resume = models.FileField(upload_to='resumes/', null=True, blank=True)
    profile_image = models.ImageField(upload_to='profile_images/', null=True, blank=True)

    def __str__(self):
        return f"{self.user.name}'s Profile"

from django.conf import settings
from django.db import models

class StaffProfile(models.Model):
    ROLE_CHOICES = [
        ('hod', 'Head of Department'),
        ('tpo', 'Training and Placement Officer'),
        ('coordinator', 'Coordinator'),
        ('principal', 'Principal'),
        ('staff', 'Staff'),
    ]

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    department = models.CharField(max_length=100, blank=True, null=True)  # Only for HOD & Coordinator
    position = models.CharField(max_length=100, blank=True, null=True)  # Optional position field

    def __str__(self):
        return f"{self.user.username} - {self.get_role_display()}"

