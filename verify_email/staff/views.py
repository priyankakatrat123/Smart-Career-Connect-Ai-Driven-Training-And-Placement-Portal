from django.shortcuts import render, redirect
from django.contrib.auth.hashers import make_password
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db import IntegrityError
from django.shortcuts import get_object_or_404
from django.http import HttpResponse
from django.utils import timezone
from .models import Company
from .utils import is_student_eligible
from django.shortcuts import render
from .utils import get_eligible_companies
from accounts.models import Profile


def coordinator_view(request):
    companies = Company.objects.order_by('-id')  # Fetch all companies
    users = User.objects.filter(profile__year="BE")
    return render(request, "staff/coordinator.html", {"companies": companies, "users": users})


from django.shortcuts import render, redirect
from .models import Company

def post_job(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        job_title = request.POST.get('job_title')
        description = request.POST.get('description')
        location = request.POST.get('location')
        salary = request.POST.get('salary')
        last_date_to_apply = request.POST.get('last_date_to_apply')
        eligibility = request.POST.get("eligibility")
        apply_link = request.POST.get('apply_link')
        pdf = request.FILES.get('pdf') 

        # Debugging: Print received data
        print("Received Data:", name, job_title, description, location, salary)

        # Ensure required fields are filled
        if not all([name, job_title, description, location]):
            error_message = "Missing required fields!"
            return render(request, 'staff/coordinator.html', {'error_message': error_message})

        try:
            Company.objects.create(
                name=name,
                job_title=job_title,
                description=description,
                location=location,
                salary=salary,  # Assuming proper type conversion if needed
                last_date_to_apply=last_date_to_apply,
                eligibility=eligibility,
                apply_link=apply_link,
                pdf=pdf
            )
            # Redirect to the coordinator page if data is stored successfully
            return redirect('staff:coordinator')
        except Exception as e:
            print("Database Error:", e)
            error_message = "Database error! Check server logs."
            return render(request, 'staff/coordinator.html', {'error_message': error_message})
    
    # If not POST, simply render the coordinator page (with form)
    return render(request, 'staff/coordinator.html')

        
def student_placement_view(request):
    if not request.user.is_authenticated:
        return redirect('login')  # Ensure you have a 'login' URL name

    try:
        student_profile = Profile.objects.get(user=request.user)
    except Profile.DoesNotExist:
        return render(request, 'accounts/student_placement.html', {'companies': []})

    eligible_companies = sorted(get_eligible_companies(student_profile), key=lambda c: c.id, reverse=True) 
    return render(request, 'accounts/student_placement.html', {'companies': eligible_companies})

from django.shortcuts import render
from django.db.models import Count
from .models import Company

def hod(request):
    # Get the count of hires per location
    location_data = list(
        Company.objects.values('location')
        .annotate(hires=Count('id'))
        .order_by('-hires')
    )

    # Get job openings per company
    company_data = list(
        Company.objects.values('name')
        .annotate(openings=Count('id'))
        .order_by('-openings')
    )

    # Get eligibility stats
    eligibility_data = list(
        Company.objects.values('eligibility')
        .annotate(count=Count('id'))
        .order_by('-count')
    )

    context = {
        'location_data': location_data,
        'company_data': company_data,
        'eligibility_data': eligibility_data,
    }
    return render(request, 'staff/hod.html', context)



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Announcement

@csrf_exempt
def add_announcement(request):
    if request.method == "POST":
        title = request.POST.get("title")
        message = request.POST.get("message")
        if title and message:
            Announcement.objects.create(title=title, message=message)
            return JsonResponse({"status": "success"})
        return JsonResponse({"status": "error", "message": "Invalid data"})
        
def get_announcements(request):
    announcements = Announcement.objects.order_by('-created_at').values("title", "message", "created_at")
    return JsonResponse({"announcements": list(announcements)})

from accounts.models import User
User = get_user_model()  # Get the custom user model

def tpo(request):
    companies = Company.objects.order_by('-id')  # Fetch all companies
    users = User.objects.filter(profile__year="BE")  # Fetch students
    placement = PlacedStudent.objects.order_by('-id')  # Fetch placed students

    return render(request, "staff/tpo.html", {
        "companies": companies,
        "users": users,
        "placement": placement,  # Pass placement data to the template
    })

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import PlacedStudent

def post_student(request):
    if request.method == "POST":
        name = request.POST.get("name")
        company = request.POST.get("company")
        salary = request.POST.get("salary")
        image = request.FILES.get("image")

        # Check for duplicates
        if PlacedStudent.objects.filter(name=name, company=company).exists():
            messages.warning(request, "This student is already placed in this company!")
        else:
            PlacedStudent.objects.create(name=name, company=company, salary=salary, image=image)
            messages.success(request, "Student placement record added successfully!")

        return redirect("staff:tpo")  # Replace with actual view name

    return redirect("post_student")  # Redirect if request is not POST

from django.shortcuts import render, redirect
from .models import PreviousYearQuestion
from django.core.files.storage import FileSystemStorage

from django.shortcuts import redirect
from django.http import HttpResponseRedirect

def upload_pdf(request):
    if request.method == 'POST':
        category = request.POST.get('category')  # Get category from form
        pdf_file = request.FILES.get('pdfFile')  # Get uploaded file
        company_name = request.POST.get('company_name', 'Unknown')  # Default to 'Unknown'

        if category and pdf_file:
            # Save PDF to database
            PreviousYearQuestion.objects.create(company_name=company_name, pdf_file=pdf_file, category=category)
        
        # ✅ Redirect to the same page after upload
        return HttpResponseRedirect(request.META.get("HTTP_REFERER", "/coordinator"))

    return redirect('coordinator')

from django.shortcuts import render
from django.db.models import Count, Max
from .models import PlacedStudent
from decimal import Decimal

# Dictionary to map department codes to department names
DEPARTMENT_NAMES = {
    'CS': 'Computer Science',
    'EC': 'Electronics & Telecommunication',
    'ME': 'Mechanical Engineering',
    'AIDS': 'Artificial Intelligence & Data Science'
}
def principal(request):
    students = PlacedStudent.objects.all().order_by('-salary')

    # Fetch department counts
    department_counts = list(
        PlacedStudent.objects.values('department')
        .annotate(count=Count('id'))
    )

    for entry in department_counts:
        entry['department_name'] = DEPARTMENT_NAMES.get(entry['department'], "Unknown")

    # Fetch top salaries by department
    top_salaries = list(
        PlacedStudent.objects.values('department')
        .annotate(max_salary=Max('salary'))
    )

    for item in top_salaries:
        item["department_name"] = DEPARTMENT_NAMES.get(item["department"], "Unknown")  # Fix
        item["max_salary"] = float(item["max_salary"]) if item["max_salary"] else 0  # Fix None issue

    print("Students:", students)
    print("Department Counts:", department_counts)
    print("Top Salaries:", top_salaries)  # Debugging

    context = {
        'students': students,
        'department_counts': department_counts,
        'top_salaries': top_salaries,
    }
    return render(request, 'staff/principal.html', context)
