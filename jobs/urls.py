from django.urls import path
from . import views

urlpatterns = [
    path('', views.job_list, name='job_list'),
    path('experienced/', views.job_list, {'job_type': 'experienced'}, name='experienced_jobs'),
    path('fresher/', views.job_list, {'job_type': 'fresher'}, name='fresher_jobs'),
    path('internship/', views.job_list, {'job_type': 'internship'}, name='internship_jobs'),
    path('<int:pk>/', views.job_detail, name='job_detail'),
    path('<int:pk>/apply/', views.apply_job, name='apply_job'),
]