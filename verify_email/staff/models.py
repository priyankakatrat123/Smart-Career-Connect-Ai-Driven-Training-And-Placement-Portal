from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings

from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    email = models.EmailField(unique=True)
    name = models.CharField(max_length=255)

    USERNAME_FIELD = 'email'  # Login using email instead of username
    REQUIRED_FIELDS = ['name']

    groups = models.ManyToManyField(
        "auth.Group",
        related_name="custom_user_groups",
        blank=True,
    )

    user_permissions = models.ManyToManyField(
        "auth.Permission",
        related_name="custom_user_permissions",
        blank=True,
    )

    def __str__(self):
        return self.email

class Company(models.Model):
    name = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255, null=True, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    last_date_to_apply = models.DateField(null=True, blank=True)
    eligibility = models.TextField(default='BE', null=True, blank=True)  # ✅ Default eligibility set to 'BE'
    apply_link = models.URLField(null=True, blank=True)  # ✅ Application link field
    pdf = models.FileField(upload_to='company_pdfs/', null=True, blank=True)  # ✅ PDF upload field

    class Meta:
        db_table = 'company'

    def __str__(self):
        return f"{self.name} - {self.job_title}"


class ArchivedCompany(models.Model):
    name = models.CharField(max_length=255)
    job_title = models.CharField(max_length=255)
    description = models.TextField()
    location = models.CharField(max_length=255, null=True, blank=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    last_date_to_apply = models.DateField(null=True, blank=True)
    eligibility = models.TextField(null=True, blank=True)
    archived_at = models.DateTimeField(auto_now_add=True)  # Timestamp when archived

    class Meta:
        db_table = 'archived_companies'

    def __str__(self):
        return f"Archived: {self.name} - {self.job_title}"


from django.db import models



class PDFFile(models.Model):
    topic_name = models.CharField(max_length=255, unique=True)  # Topic name
    pdf_file = models.FileField(upload_to='pdfs/')  # Store PDFs in media/pdfs/

    def __str__(self):
        return self.topic_name


from django.utils.timezone import now
from datetime import timedelta
from django.db import models

class Announcement(models.Model):
    title = models.CharField(max_length=255)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        # Delete old announcements before saving a new one
        expiration_date = now() - timedelta(days=7)
        Announcement.objects.filter(created_at__lt=expiration_date).delete()
        super().save(*args, **kwargs)

class PlacedStudent(models.Model):
    DEPARTMENT_CHOICES = [
        ("CS", "Computer Science"),
        ("EC", "Electronics & Communication"),
        ("AIDS", "Artificial Intelligence & Data Science"),
        ("ME", "Mechanical Engineering"),
    ]

    name = models.CharField(max_length=255)
    company = models.CharField(max_length=255)
    salary = models.DecimalField(max_digits=10, decimal_places=2)
    department = models.CharField(max_length=10, choices=DEPARTMENT_CHOICES)  # Dropdown options
    image = models.ImageField(upload_to="student_images/")

    def __str__(self):
        return f"{self.name} - {self.department}"

from django.db import models
class HOD(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=255)
    position = models.CharField(max_length=10, default="HOD")

    def __str__(self):
        return f"{self.user.name} - {self.position}"


class Coordinator(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    department = models.CharField(max_length=255)
    position = models.CharField(max_length=10, default="Coordinator")

    def __str__(self):
        return f"{self.user.name} - {self.position}"


class Principal(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    position = models.CharField(max_length=20, default="Principal")

    def __str__(self):
        return f"{self.user.name} - {self.position}"


class TPO(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    position = models.CharField(max_length=10, default="TPO")

    def __str__(self):
        return f"{self.user.name} - {self.position}"

class PreviousYearQuestion(models.Model):
    company_name = models.CharField(max_length=255, blank=True, null=True)
    pdf_file = models.FileField(upload_to='pdfs/')
    category = models.CharField(max_length=50)

    def _str_(self):
        return f"{self.company_name} - {self.category}"