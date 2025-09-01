from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views
# from custom_admin.views import user_login

urlpatterns = [
    path('', views.home, name='home'),  
    path('register/', views.register, name='register'),  
    path('login/', views.login_view, name='login'),  
    path('student_dashboard/', views.student_dashboard, name='student_dashboard'),
    path('edit_profile/', views.edit_profile, name='edit_profile'),
    path('aptitude/',views.aptitude,name='aptitude'),
    path('coding/', views.coding, name='coding'),
    path('logout/', views.logout, name='logout'),
    path('otp-verify/', views.verify_otp, name='otp_verify'), 
    path('forgot-password/', views.ForgotPassword, name='forgot_password'),  
    path('reset-password/<str:user>/', views.NewPasswordPage, name='reset_password'),
    path('user_login/',views.user_login,name='user_login'),
    path('hrmock/', views.hrmock, name='hrmock'),
    path('interview_page/', views.interview_page, name='interview_page'),
    path('analyze_text/', views.analyze_text, name='analyze_text'),
    path('extract_questions_from_pdf/', views.extract_questions_from_pdf, name='extract_questions_from_pdf'),
    path('get_next_question/', views.get_next_question, name='get_next_question'),
    path('feedback/', views.feedback_page, name='feedback_page'),
    path('stop_interview/', views.stop_interview, name='stop_interview'), 
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

