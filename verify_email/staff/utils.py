import re
import spacy
from .models import Company
from accounts.models import Profile

# Load NLP model
nlp = spacy.load("en_core_web_sm")

def extract_eligibility(eligibility_text):
    """
    Extracts eligibility criteria dynamically from job descriptions.
    Handles conditions like:
      - "10th: >70%, 12th: >=75%, CGPA: 7.5, BE only"
      - "Throughout academy 70% or above"
      - "BE and 10 and 12 must be greater than 75%"
    """
    criteria = {
        'cgpa': None,
        'tenth': None,
        'twelfth': None,
        'branch': None,  
        'year': "BE",  # Default to BE unless specified
    }
    
    if not eligibility_text:
        return criteria

    text = eligibility_text.lower().strip()
    doc = nlp(text)  
    tokens = [token.text for token in doc]  # Use spaCy for tokenization

    # Extract percentage dynamically
    percentage_match = re.findall(r'(\d{1,3})\s*%', text)
    min_percentage = max(map(int, percentage_match)) if percentage_match else 0

    # Extract CGPA
    cgpa_match = re.search(r'cgpa\s*[:>=]\s([\d.]+)', text)
    if cgpa_match:
        criteria['cgpa'] = float(cgpa_match.group(1))

    # Extract 10th Marks
    if "10th" in tokens or "10" in tokens:
        criteria['tenth'] = min_percentage

    # Extract 12th Marks
    if "12th" in tokens or "12" in tokens:
        criteria['twelfth'] = min_percentage

    # Handle "Throughout academy X% or above"
    if "throughout" in tokens or "academy" in tokens:
        criteria['tenth'] = min_percentage
        criteria['twelfth'] = min_percentage

    # Handle "BE and 10 and 12 must be greater than X%"
    if "be" in tokens and "10" in tokens and "12" in tokens:
        criteria['tenth'] = min_percentage
        criteria['twelfth'] = min_percentage
        criteria['cgpa'] = min_percentage / 10  # Convert percentage to CGPA scale

    # Handle Year Eligibility (SE/TE/FE)
    year_match = re.search(r'\b(SE|TE|FE)\b', text)
    if year_match:
        criteria['year'] = year_match.group(1)

    return criteria


def is_student_eligible(company, student):
    """
    Checks if the student profile meets the company's eligibility criteria.
    """
    criteria = extract_eligibility(company.eligibility)

    student_tenth = getattr(student, "tenth_marks", None)
    student_twelfth = getattr(student, "twelfth_marks", None)
    student_cgpa = getattr(student, "aggregate_marks", None)
    student_year = getattr(student, "year", None)

    if student_tenth is None or student_twelfth is None or student_cgpa is None:
        return False  # Incomplete student data

    # Check if the student's year matches the eligibility criteria
    if criteria['year'] and student_year != criteria['year']:
        return False

    # Check 10th & 12th Marks
    if (
        criteria.get('tenth') is not None and student_tenth < criteria['tenth'] or
        criteria.get('twelfth') is not None and student_twelfth < criteria['twelfth']
    ):
        return False

    # Check CGPA
    if criteria.get('cgpa') is not None and student_cgpa < criteria['cgpa']:
        return False

    return True  # Eligible if all conditions pass


def get_eligible_companies(student):
    """
    Returns a list of companies where the student meets the eligibility criteria.
    """
    companies = Company.objects.all()
    return [company for company in companies if is_student_eligible(company, student)]
