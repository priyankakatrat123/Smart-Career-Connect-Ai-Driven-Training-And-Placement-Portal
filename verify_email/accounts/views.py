from django.shortcuts import render, redirect, get_object_or_404
from django.core.mail import send_mail
from django.conf import settings
from django.contrib.auth import authenticate, login, logout as django_logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import EditProfileForm
from .models import Profile, Student
from datetime import datetime, timedelta
import random
from django.contrib.auth.models import User
from django.http import HttpResponse
from accounts.models import User 
from staff.models import PlacedStudent  # Import the model

def home(request):
    placed_students = PlacedStudent.objects.all()
    return render(request, 'accounts/home.html', {'placed_students': placed_students})


registration_data={}
def register(request):
    User = get_user_model()
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        if password != confirm_password:
            messages.error(request, "Passwords do not match.")
            return render(request, "accounts/register.html")

        otp = random.randint(100000, 999999)
        otp_timestamp = datetime.now()
        request.session['registration_data'] = {
            'name': name,
            'email': email,
            'password': password,
            'otp': otp,
            'otp_timestamp': otp_timestamp.strftime("%Y-%m-%d %H:%M:%S")
        }

        try:
            send_mail(
                "Your OTP for Registration",
                f"Your OTP is {otp}. This OTP is valid for 3 minutes.",
                settings.DEFAULT_FROM_EMAIL,
                [email],
                fail_silently=False,
            )
            return redirect("otp_verify")
        except Exception as e:
            messages.error(request, "Error sending OTP. Please try again.")
            print(e)

    return render(request, "accounts/register.html")


def verify_otp(request):
    User = get_user_model()
    if request.method == "POST":
        user_otp = request.POST.get("otp")
        session_data = request.session.get("registration_data")

        if session_data:
            otp = session_data.get("otp")
            otp_timestamp = datetime.strptime(session_data.get("otp_timestamp"), "%Y-%m-%d %H:%M:%S")
            current_time = datetime.now()


            if int(user_otp) == otp:
                user = User.objects.create_user(
                    username=session_data['email'],
                    email=session_data['email'],
                    password=session_data['password']
                )
                student = Student.objects.create(user=user, name=session_data['name'], email=session_data['email'])
                Profile.objects.create(user=user)

                messages.success(request, 'Registration successful. Please log in.')
                return redirect('login')

            messages.error(request, "Invalid OTP. Please try again.")

    return render(request, "accounts/otp_verify.html")

def login_view(request):
    if request.method == 'POST':
        email = request.POST.get('email')  # Use .get() instead of directly indexing
        password = request.POST.get('password')

        user = authenticate(request, username=email, password=password)

        if user is not None:
            login(request, user)
            return redirect('student_dashboard')
        else:
            messages.error(request, 'Invalid email or password')
            return redirect('login')

    return render(request, 'accounts/login.html')


from staff.utils import is_student_eligible, extract_eligibility  # Ensure these exist
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Student, Profile
from staff.models import Company
from staff.utils import extract_eligibility  # Ensure this function is correctly imported

@login_required
def student_dashboard(request):
    print(f"User {request.user} is logged in.")  # Debugging line
    try:
        student = Student.objects.get(user=request.user)
        print(f"Student found: {student}")  # Debugging line
    except Student.DoesNotExist:
        messages.error(request, 'Student information does not exist.')
        return redirect('home')

    try:
        profile = Profile.objects.get(user=request.user)
        print(f"Profile found: {profile}")  # Debugging line
    except Profile.DoesNotExist:
        messages.error(request, 'Profile does not exist.')
        return redirect('home')

    def is_student_eligible(company, student):
        """Checks if a student meets the eligibility criteria for a given company."""
        criteria = extract_eligibility(company.eligibility)

        # -- Check 10th Marks --
        if criteria['tenth'] is not None and (profile.tenth_marks is None or profile.tenth_marks < criteria['tenth']):
            return False
        
        # -- Check 12th Marks --
        if criteria['twelfth'] is not None and (profile.twelfth_marks is None or profile.twelfth_marks < criteria['twelfth']):
            return False

        # -- Check CGPA --
        if criteria['cgpa'] is not None:
            required = criteria['cgpa']
            if "cgpa" in company.eligibility.lower() and required <= 10:
                required *= 10  # Convert CGPA scale if needed
            if profile.aggregate_marks is None or profile.aggregate_marks < required:
                return False

        # -- Check Branch --
        if criteria['branch'] is not None:
            if not profile.department or profile.department.upper() not in criteria['branch']:
                return False

        # -- Check Year --
        if criteria['year'] is not None and profile.year.upper() != criteria['year']:
            return False

        return True

    # Get all companies and filter by eligibility
    companies = [company for company in Company.objects.all() if is_student_eligible(company, student)]

    # Determine overall eligibility
    is_eligible = bool(companies)

    return render(request, 'accounts/student_dashboard.html', {
        'student': student,
        'profile': profile,
        'companies': companies,
        'is_eligible': is_eligible,
    })


@login_required
def edit_profile(request):
    # Retrieve the Profile instance linked to the logged-in user
    student = get_object_or_404(Student, email=request.user.email) 
    profile, created = Profile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = EditProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully.')
            return redirect('student_dashboard')
        else:
            print("Form errors:", form.errors)  # Debugging line to view form errors in console
    else:
        form = EditProfileForm(instance=profile)
    
    return render(request, 'accounts/edit_profile.html', {
        'form': form,
        'profile':profile,
        'student_name': student.name,
        'student_email': student.email
    })



from staff.models import PreviousYearQuestion

def aptitude(request):
    # Fetch only Aptitude PDFs from the database (case-insensitive)
    pdfs = PreviousYearQuestion.objects.filter(category__iexact='Aptitude')
    return render(request, 'accounts/aptitude.html', {'pdfs': pdfs})

def coding(request):
    coding_pdfs = PreviousYearQuestion.objects.filter(category="coding")  # Fetch coding PDFs
    return render(request, 'accounts/coding.html', {'coding_pdfs': coding_pdfs})
    
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)

def logout(request):
    logout(request)
    return redirect('login')

def ForgotPassword(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        print("Email:", email)
        
        if User.objects.filter(email=email).exists():
            user = User.objects.get(email=email)
            print("User exists")
            
            # Generate reset link
            reset_link = f"http://127.0.0.1:8000/accounts/reset-password/{user.username}/"

            
            # Send email
            send_mail(
                "Reset Your Password",
                f"Hi {user.username},\n\nTo reset your password, click the link below:\n{reset_link}\n\nThank you.",
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )
            return render(request, 'accounts/password_reset_email.html')
        else:
            return HttpResponse("This email is not registered with us.")
    
    return render(request, 'accounts/forgot_password.html')


# New Password Page View
def NewPasswordPage(request, user):
    try:
        userid = User.objects.get(username=user)
        print("User ID:", userid)
    except User.DoesNotExist:
        return HttpResponse("Invalid user.")
    
    if request.method == 'POST':
        pass1 = request.POST.get('password1')
        pass2 = request.POST.get('password2')

        if pass1 == pass2:
            userid.set_password(pass1)
            userid.save()
            return HttpResponse("Password has been reset successfully. You can now log in with your new password.")
        else:
            return HttpResponse("Passwords do not match. Please try again.")
    
    return render(request, 'accounts/new_password.html')


def user_login(request):
    if request.method == "POST":
        print(f"DEBUG: POST data received - {request.POST}")  # Debugging

        email = request.POST.get("email")  # Getting email from form
        password = request.POST.get("password")

        if not email or not password:
            messages.error(request, "Email or password is missing.")
            print("DEBUG: Missing email or password")
            return render(request, "accounts/login.html")

        # Authenticate using email instead of username
        try:
            user = User.objects.get(email=email)  # Get user by email
            username = user.username  # Retrieve username from user model
            user = authenticate(request, username=username, password=password)
        except User.DoesNotExist:
            user = None

        print(f"DEBUG: Attempting login for {email}")  # Debugging

        if user is not None:
            print("DEBUG: User authenticated successfully")  # Debugging
            login(request, user)

            if hasattr(user, "staffprofile"):
                role = user.staffprofile.role
                print(f"DEBUG: User role is {role}")  # Debugging

                if role == "hod":
                    return redirect("staff:hod")  
                elif role == "tpo":
                    return redirect("staff:tpo")
                elif role == "coordinator":
                    return redirect("staff:coordinator")
                elif role == "principal":
                    return redirect("staff:principal")
                else:
                    messages.error(request, "Invalid role assigned.")
                    print("DEBUG: Invalid role assigned")
            else:
                messages.error(request, "No staff profile found.")
                print("DEBUG: No staff profile found")  # Debugging
        else:
            messages.error(request, "Invalid email or password.")
            print("DEBUG: Authentication failed")  # Debugging

    return render(request, "accounts/login.html")


from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
import spacy
import random
import os
import pdfplumber
from django.conf import settings
import string
import re
from accounts.pose_detection import analyze_posture_eye_contact

# Load spaCy model
nlp = spacy.load("en_core_web_md")

# ============================
# PDF Question Extraction Functions
# ============================
import warnings
import pdfplumber

def extract_questions_from_pdf(pdf_path):
    """Extract questions from a single PDF while suppressing warnings."""
    questions = []
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")  # Suppress warnings
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        questions += [line.strip() for line in text.splitlines() if line.strip().endswith('?')]
    except Exception as e:
        print(f"Error processing {pdf_path}: {e}")
    return questions


def load_questions_to_session(request):
    """Load questions from all PDFs into the session."""
    pdf_dir = os.path.join(settings.MEDIA_ROOT, 'interview_pdfs')
    pdf_files = [os.path.join(pdf_dir, file) for file in os.listdir(pdf_dir) if file.endswith('.pdf')]
    questions = []
    for pdf in pdf_files:
        questions.extend(extract_questions_from_pdf(pdf))
    request.session['question_list'] = questions
    request.session['asked_questions'] = []

# ============================
# Interview Views
# ============================
def hrmock(request):
    """Instruction page and initialize session."""
    request.session.pop("confidence_scores", None)
    request.session.pop("asked_questions", None)
    request.session.pop("last_answer", None)
    load_questions_to_session(request)
    return render(request, 'accounts/hrinterview.html')

def interview_page(request):
    """Render interview page."""
    start_tracking()
    return render(request, 'accounts/interview.html')


import subprocess
import os

def start_tracking():
    script_path = os.path.join(os.path.dirname(__file__), "pose_detection.py")
    subprocess.Popen(["python", script_path], shell=True)


# ============================
# Question Selection
# ============================
def get_random_question_from_pdf(request):
    questions = request.session.get('question_list', [])
    asked = request.session.get('asked_questions', [])

    remaining = [q for q in questions if q not in asked]
    if not remaining:
        return JsonResponse({"error": "All questions have been asked."}, status=400)

    question = random.choice(remaining)
    asked.append(question)
    request.session['asked_questions'] = asked
    request.session.modified = True

    return JsonResponse({"question": question})

def select_question_based_on_answer(request, previous_answer):
    questions = request.session.get('question_list', [])
    asked = request.session.get('asked_questions', [])

    remaining = [q for q in questions if q not in asked]
    if not remaining:
        return None

    answer_doc = nlp(previous_answer)
    scored = [(q, answer_doc.similarity(nlp(q))) for q in remaining]
    question = max(scored, key=lambda x: x[1])[0]

    asked.append(question)
    request.session['asked_questions'] = asked
    request.session.modified = True

    return question

# ============================
# Text Analysis
# ============================
def normalize_token(token):
    return re.sub(r'(.)\\1+', r'\\1', token.strip(string.punctuation))

@csrf_exempt
def analyze_text(request):
    data = json.loads(request.body)
    text = data.get("text", "").lower().strip()

    if not text:
        return JsonResponse({"error": "No text provided."}, status=400)

    doc = nlp(text)
    hesitation_words = {"um", "uh", "hmm", "maybe", "probably", "like"}
    multi_word_phrases = {"i think", "not sure"}

    hesitation_count = sum(1 for token in doc if token.text in hesitation_words)
    hesitation_count += sum(text.count(phrase) for phrase in multi_word_phrases)

    confidence_score = max(0, round((1 - hesitation_count / (len(doc) + 1)) * 100, 2))  # Ensure it's not negative

    # Store confidence scores
    confidence_scores = request.session.get("confidence_scores", [])
    confidence_scores.append(confidence_score)
    request.session["confidence_scores"] = confidence_scores
    request.session.modified = True

    # Tone detection logic
    tone = (
        "Positive" if any(w in text for w in ["excited", "happy", "great", "amazing", "confident"])
        else "Nervous" if any(w in text for w in ["nervous", "worried", "anxious", "unsure"])
        else "Negative" if any(w in text for w in ["angry", "frustrated", "bad", "upset"])
        else "Neutral"
    )

    return JsonResponse({"confidence": confidence_score, "tone": tone})


# ============================
# Get Next Question
# ============================
@csrf_exempt
def get_next_question(request):
    if request.method == "POST":
        data = json.loads(request.body)
        previous_answer = data.get("previous_answer", "").strip()
        
        if not previous_answer:
            return get_random_question_from_pdf(request)

        question = select_question_based_on_answer(request, previous_answer)
        if not question:
            return JsonResponse({"error": "No more questions."}, status=400)
        
        return JsonResponse({"question": question})
    
    return JsonResponse({"error": "Invalid request."}, status=400)



# ============================
# Feedback
# ============================

from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
import string
import json
from accounts.pose_detection import analyze_posture_eye_contact

@csrf_exempt
def feedback_page(request):
    try:
        posture_score, eye_contact_score = analyze_posture_eye_contact()
    except Exception as e:
        print(f"Error running posture analysis: {e}")
        posture_score, eye_contact_score = None, None  

    # ✅ Retrieve the last confidence score
    confidence_scores = request.session.get("confidence_scores", [])
    confidence = confidence_scores[-1] if confidence_scores else "N/A"

    # ✅ Retrieve all answers
    all_answers = request.session.get("all_answers", [])

    # ✅ Default tone to "Neutral" if no answers exist
    tone = "Neutral"
    if all_answers:
        combined_text = " ".join(all_answers).translate(str.maketrans('', '', string.punctuation)).lower()
        if any(w in combined_text for w in ["excited", "happy", "great", "amazing", "confident"]):
            tone = "Positive"
        elif any(w in combined_text for w in ["nervous", "worried", "anxious", "unsure"]):
            tone = "Nervous"
        elif any(w in combined_text for w in ["angry", "frustrated", "bad", "upset"]):
            tone = "Negative"

    # ✅ Improved Feedback Messages for Posture & Eye Contact
    def get_feedback(score, category):
        if score is None:
            return f"No {category} data available."
        
        if category == "posture":
            if score >= 90:
                return "Your posture is **excellent**! Keep sitting upright with confidence! 🏆"
            elif score >= 75:
                return "Your posture is **good**, but make sure to maintain it throughout the interview. 👍"
            elif score >= 60:
                return "Your posture is **fair**. Try to sit straighter and avoid slouching. 🪑"
            elif score >= 40:
                return "Your posture is **poor**. Sit up straight to appear more confident! 🔄"
            else:
                return "Your posture **needs serious improvement**. Slouching too much can hurt your presence. 🚨"

        elif category == "eye contact":
            if score >= 90:
                return "Your eye contact is **outstanding**! You maintain great engagement! 👀🔥"
            elif score >= 75:
                return "Your eye contact is **strong**, but try to keep it steady without staring. 👌"
            elif score >= 60:
                return "Your eye contact is **average**. Look at the interviewer more consistently. 🎯"
            elif score >= 40:
                return "Your eye contact is **weak**. Avoid looking away too much. 🔄"
            else:
                return "Your eye contact **needs major improvement**. Lack of eye contact can show insecurity. 🚨"

    posture_feedback = get_feedback(posture_score, "posture")
    eye_contact_feedback = get_feedback(eye_contact_score, "eye contact")

    return render(request, 'accounts/feedback.html', {
        "confidence": confidence,
        "tone": tone,  # Now correctly returns "Neutral" if no answers exist
        "posture_feedback": posture_feedback,
        "eye_contact_feedback": eye_contact_feedback
    })


@csrf_exempt
def stop_interview(request):
    if request.method == "POST":
        data = json.loads(request.body)
        request.session["last_answer"] = data.get("final_answer", "")
        request.session.modified = True
        return JsonResponse({"redirect_url": "/accounts/feedback/"})

    return JsonResponse({"error": "Invalid request."}, status=400)

