from django.urls import path
from . import views

urlpatterns = [
    path('', views.courses_home, name='courses_home'),
    path('enroll/<int:pk>/', views.enroll_course, name='enroll_course'),
    path('test/<int:pk>/', views.take_test, name='take_test'),
    path('test/result/<int:pk>/', views.test_result, name='test_result'),
    path('challenges/', views.skill_challenges, name='skill_challenges'),
]