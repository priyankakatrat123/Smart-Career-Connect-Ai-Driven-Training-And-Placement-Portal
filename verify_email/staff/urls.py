from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views
from .views import post_job

app_name = "staff"
urlpatterns = [
    path('coordinator/', views.coordinator_view, name='coordinator'),
    path('post_job/', views.post_job, name='post_job'),
    path('student_placement_view/',views.student_placement_view,name='student_placement_view'),
    path('hod/',views.hod,name='hod'),
    path('add_announcement/', views.add_announcement, name='add_announcement'),
    path('get_announcements/', views.get_announcements, name='get_announcements'),
    path('tpo/', views.tpo, name='tpo'),
    path('principal/',views.principal, name='principal'),
    path('post_student/',views.post_student ,name='post_student'),
    path('upload_pdf/',views.upload_pdf,name='upload_pdf'),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

