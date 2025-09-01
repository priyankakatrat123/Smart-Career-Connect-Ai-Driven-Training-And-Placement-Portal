# custom_admin/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from accounts.models import User, Student,Profile
from accounts.models import Profile
from custom_admin.forms import UserUpdateForm, StudentUpdateForm, ProfileUpdateForm ,StudentForm
from django.db import transaction
from django.contrib.auth.decorators import user_passes_test
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.http import Http404
from django.urls import reverse
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import login
from django.contrib.auth import logout as auth_logout
from django.http import HttpResponse
from django.db.models import Q


def admin_login(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('user_dashboard')  # Redirect to the user dashboard after successful login
    else:
        form = AuthenticationForm()
    return render(request, 'custom_admin/admin_login.html', {'form': form})

# Display All Users for Admin
@login_required
def user_dashboard(request):
    # Filter users to show only students, excluding admins
    users = User.objects.filter(student__isnull=False)  # Fetch only users with student data
    
    return render(request, 'custom_admin/user_dashboard.html', {'users': users})

# Update User Profile
def update_student_profile(request, pk):
    user = get_object_or_404(User, pk=pk)
    
    # Ensure that the user has a related student and profile
    try:
        student = user.student
    except Student.DoesNotExist:
        raise Http404("Student profile does not exist for this user")

    try:
        profile = user.profile
    except Profile.DoesNotExist:
        raise Http404("Profile does not exist for this user")
    
    if request.method == 'POST':
        student_form = StudentUpdateForm(request.POST, instance=student)
        profile_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)

        if student_form.is_valid() and profile_form.is_valid():
            student_form.save()
            profile_form.save()
            return redirect('user_dashboard')  # Redirect to the user dashboard after saving

    else:
        student_form = StudentUpdateForm(instance=student)
        profile_form = ProfileUpdateForm(instance=profile)

    return render(request, 'custom_admin/update_user.html', {
        'student_form': student_form,
        'profile_form': profile_form
    })
# Delete User and Profile
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()  
    messages.success(request, 'User and profile deleted successfully!')
    return redirect('user_dashboard')

def custom_logout(request):
    auth_logout(request)  # Call the built-in logout function
    return redirect('/custom-admin/') 


from django.db.models import Q

def student_management(request):
    # Start with all students
    students = Student.objects.all()

    # Get filters from request
    search_name = request.GET.get('search_name', '').strip()
    department = request.GET.get('department', '').strip()
    year = request.GET.get('year', '').strip()
    min_marks_10th = request.GET.get('min_marks_10th', '').strip()
    min_marks_12th = request.GET.get('min_marks_12th', '').strip()
    min_aggregate_marks = request.GET.get('min_aggregate_marks', '').strip()

   
    filter_conditions = Q()

    # Apply search filter (if any search term is provided)
    if search_name:
        filter_conditions &= Q(name__icontains=search_name)  # Filter by name if search term is provided

    # Apply other filters (only if the filter value is provided)
    if department:
        filter_conditions &= Q(user__profile__department=department)
    if year:
        filter_conditions &= Q(user__profile__year=year)
    if min_marks_10th:
        filter_conditions &= Q(user__profile__tenth_marks__gte=float(min_marks_10th))
    if min_marks_12th:
        filter_conditions &= Q(user__profile__twelfth_marks__gte=float(min_marks_12th))
    if min_aggregate_marks:
        filter_conditions &= Q(user__profile__aggregate_marks__gte=float(min_aggregate_marks))

    # If no filter or search term is applied, don't display results
    if filter_conditions:
        students = students.filter(filter_conditions)
    else:
        students = []  # No results if no filters or search term are applied

    return render(request, 'custom_admin/student_management.html', {
        'students': students,
    })



def add_student(request):
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        password = request.POST['password']
        confirm_password = request.POST['confirm_password']
        department = request.POST['department']
        year = request.POST['year']

        # Check if passwords match
        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return redirect('student_management')  # Redirect to avoid losing form data

        # Check if the email is already registered
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email is already registered.")
            return redirect('student_management')

        # Create the user (ensure both username and email are set properly)
        user = User.objects.create_user(
            username=email,  # Username is set to email
            email=email,
            password=password
        )

        # Create the student (ensure email is also passed here)
        student = Student.objects.create(user=user, name=name, email=email)

        # Create the profile (add department and year)
        Profile.objects.create(user=user, department=department, year=year)

        # Redirect to the student management page
        messages.success(request, "Student added successfully!")
        return redirect('student_management')

    return render(request, 'custom_admin/student_management.html')


from django.db.models import Count
from django.contrib.auth.decorators import login_required
from django.db.models import Count

def reports(request):
    department_data = list(Profile.objects.values('department').annotate(department_count=Count('id')))

    year_data = list(Profile.objects.values('year').annotate(year_count=Count('id')))

    all_data = Profile.objects.values('department', 'year').annotate(year_count=Count('id'))

    years = ['BE', 'TE', 'SE', 'FE']
    department_yearly_data = {}
    for entry in all_data:
        department = entry['department']
        year = entry['year']
        count = entry['year_count']
        if department not in department_yearly_data:
            department_yearly_data[department] = {year: 0 for year in years}  # Initialize all years with 0
        department_yearly_data[department][year] = count

    context = {
        'department_data': department_data,
        'year_data': year_data,
        'department_yearly_data': department_yearly_data,
    }

    return render(request, 'custom_admin/reports.html', context)


def delete_students(request):
    if request.method == "POST":
        year = request.POST.get('year', '').strip()
        department = request.POST.get('branch', '').strip()  # Using 'branch' as 'department'

        filters = {}
        valid_fields = [field.name for field in Profile._meta.get_fields()]  # We check the Profile model for fields

        # Filter based on year and/or department in the Profile model
        if year and 'year' in valid_fields:
            filters['year'] = year
        if department and 'department' in valid_fields:
            filters['department'] = department

        if filters:
            # Get the profiles based on the filters
            profiles_to_delete = Profile.objects.filter(**filters)

            if profiles_to_delete.exists():
                # Get all users related to these profiles
                users_to_delete = [profile.user for profile in profiles_to_delete]

                # Delete profiles
                deleted_profiles_count, _ = profiles_to_delete.delete()

                # Now delete related users (if profiles were deleted)
                deleted_users_count = User.objects.filter(id__in=[user.id for user in users_to_delete]).delete()

                # Combine the deleted counts
                total_deleted = deleted_profiles_count + deleted_users_count[0]
                messages.success(request, f"Deleted {total_deleted} records successfully!")
            else:
                messages.warning(request, "No profiles found for the given criteria.")
        else:
            messages.error(request, "Invalid filters. Please check field names.")

    return redirect('student_management')

from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Q
from staff.models import Company

def manage_company(request):
    companies = Company.objects.all()

    # Get filters from request
    search_name = request.GET.get('search_name', '').strip()
    job_title = request.GET.get('job_title', '').strip()
    description = request.GET.get('description', '').strip()
    location = request.GET.get('location', '').strip()
    salary = request.GET.get('salary', '').strip()
    last_date_to_apply = request.GET.get('last_date_to_apply', '').strip()
    eligibility = request.GET.get('eligibility', '').strip()

    # Create filtering conditions
    filter_conditions = Q()

    if search_name:
        filter_conditions &= Q(name__icontains=search_name)
    if job_title:
        filter_conditions &= Q(job_title__icontains=job_title)
    if description:
        filter_conditions &= Q(description__icontains=description)
    if location:
        filter_conditions &= Q(location__icontains=location)
    if salary:
        try:
            filter_conditions &= Q(salary__gte=float(salary))
        except ValueError:
            pass  # Ignore invalid salary input
    if last_date_to_apply:
        filter_conditions &= Q(last_date_to_apply=last_date_to_apply)
    if eligibility:
        filter_conditions &= Q(eligibility__icontains=eligibility)

    companies = companies.filter(filter_conditions)

    return render(request, 'custom_admin/manage_company.html', {
        'company': companies,
    })

def add_company(request):
    if request.method == 'POST':
        name = request.POST['name']
        job_title = request.POST['job_title']
        description = request.POST['description']
        location = request.POST['location']
        salary = request.POST['salary']
        last_date_to_apply = request.POST['last_date_to_apply']
        eligibility = request.POST['eligibility']

        Company.objects.create(
            name=name,
            job_title=job_title,
            description=description,
            location=location,
            salary=salary,
            last_date_to_apply=last_date_to_apply,
            eligibility=eligibility
        )

        messages.success(request, "Company added successfully!")
        return redirect('manage_company')

    return render(request, 'custom_admin/manage_company.html')

from django.shortcuts import redirect
from django.contrib import messages
from django.db.models import Q
from staff.models import Company

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from staff.models import Company

def delete_company(request, company_id):
    company = get_object_or_404(Company, id=company_id)  # Get the company or return 404

    company_name = company.name  # Store company name before deletion
    company.delete()  # Delete the company

    messages.success(request, f'Company "{company_name}" deleted successfully!')
    return redirect('manage_company')  # Redirect to company management page



def view_company(request):
    companies = Company.objects.order_by('-id')  # LIFO order
    return render(request, "custom_admin/view_company.html", {"companies": companies})

from django.shortcuts import render
from django.db.models import Count
from staff.models import Company

def placement_record(request):
    # Count companies per location
    location_data = Company.objects.values('location').annotate(hires=Count('id'))
    
    # Count job openings per company
    company_data = Company.objects.values('name').annotate(openings=Count('id'))

    # Count companies per eligibility criteria
    eligibility_data = Company.objects.values('eligibility').annotate(count=Count('id'))

    context = {
        'location_data': list(location_data),
        'company_data': list(company_data),
        'eligibility_data': list(eligibility_data),
    }

    return render(request, 'custom_admin/placement_record.html', context)

from .forms import CompanyForm

def edit_company(request, id):
    company = get_object_or_404(Company, id=id)
    if request.method == 'POST':
        form = CompanyForm(request.POST, instance=company)
        if form.is_valid():
            form.save()
            return redirect('user_dashboard')  # Redirect to the dashboard or relevant page
    else:
        form = CompanyForm(instance=company)
    return render(request, 'custom_admin/edit_company.html', {'form': form})

from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from staff.models import Company

def delete_company(request, company_id):
    company = get_object_or_404(Company, id=company_id)  # Get the company or return 404

    company_name = company.name  # Store company name before deletion
    company.delete()  # Delete the company

    messages.success(request, f'Company "{company_name}" deleted successfully!')
    return redirect('view_company')  # Redirect to company management page


from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import StaffRegistrationForm

def register_staff(request):
    if request.method == "POST":
        form = StaffRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Staff member added successfully!")
            return redirect("user_dashboard")  # Redirect to the same page or dashboard
    else:
        form = StaffRegistrationForm()

    return render(request, "custom_admin/add_staff.html", {"form": form})

