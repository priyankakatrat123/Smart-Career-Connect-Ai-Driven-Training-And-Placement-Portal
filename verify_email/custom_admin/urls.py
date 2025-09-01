# urls.py
from django.urls import path
from . import views  # Ensure that views are imported correctly

urlpatterns = [
    path('', views.admin_login, name='admin_login'), 
    path('user_dashboard/', views.user_dashboard, name='user_dashboard'),
    path('update-profile/<int:pk>/', views.update_student_profile, name='update_student_profile'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('logout/', views.custom_logout, name='logout'),
    path('student-management/', views.student_management, name='student_management'),
    path('add-student/', views.add_student, name='add_student'),
    path('reports/',views.reports,name='reports'),
    path('delete_students/', views.delete_students, name='delete_students'),
    path('manage_company/',views.manage_company,name='manage_company'),
    path('view_company/', views.view_company, name='view_company'),
    path('add_company/', views.add_company ,name='add_company'),
    path('delete_company/', views.delete_company ,name='delete_company'),
    path('placement_record/', views.placement_record, name='placement_record'),  
    path('company/edit/<int:id>/', views.edit_company, name='edit_company'),
    path('company/delete/<int:company_id>/', views.delete_company, name='delete_company'),
    path('register_staff/', views.register_staff, name='register_staff'),
]