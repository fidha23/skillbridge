from django.urls import path
from . import views

urlpatterns = [
    path('', views.smart_dashboard, name='smart_dashboard'),
    path('skill-gap/<int:pk>/', views.skill_gap, name='skill_gap'),
    path('resume-roaster/', views.resume_roaster, name='resume_roaster'),
    path('roadmap/', views.roadmap_generator, name='roadmap_generator'),
    path('roadmap/<int:pk>/', views.view_roadmap, name='view_roadmap'),
    path('interview/', views.interview_warroom, name='interview_warroom'),
    path('interview/practice/', views.interview_practice, name='interview_practice'),
    path('interview/result/<int:pk>/', views.interview_result, name='interview_result'),
    path('salary/', views.salary_meter, name='salary_meter'),
    path('fake-jobs/', views.fake_job_detector, name='fake_job_detector'),
    path('fake-jobs/report/<int:pk>/', views.report_job, name='report_job'),
    path('mentors/', views.mentor_connect, name='mentor_connect'),
    path('mentors/request/<int:pk>/', views.request_mentor, name='request_mentor'),
    path('placements/', views.placement_leaderboard, name='placement_leaderboard'),
]