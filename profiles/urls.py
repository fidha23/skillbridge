from django.urls import path
from . import views

urlpatterns = [
    path('', views.profile_view, name='profile'),
    path('edit/', views.edit_profile, name='edit_profile'),
    path('skill/add/', views.add_skill, name='add_skill'),
    path('skill/delete/<int:pk>/', views.delete_skill, name='delete_skill'),
    path('experience/add/', views.add_experience, name='add_experience'),
    path('experience/delete/<int:pk>/', views.delete_experience, name='delete_experience'),
    path('education/add/', views.add_education, name='add_education'),
    path('education/delete/<int:pk>/', views.delete_education, name='delete_education'),
    path('certificate/add/', views.add_certificate, name='add_certificate'),
    path('certificate/delete/<int:pk>/', views.delete_certificate, name='delete_certificate'),
    path('achievement/add/', views.add_achievement, name='add_achievement'),
    path('achievement/delete/<int:pk>/', views.delete_achievement, name='delete_achievement'),
    path('resume/upload/', views.upload_resume, name='upload_resume'),
]