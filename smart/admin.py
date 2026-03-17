from django.contrib import admin
from .models import (ResumeAnalysis, RoadmapGoal, InterviewQuestion,
    InterviewAttempt, SalaryData, JobVerification,
    MentorProfile, MentorRequest, PlacementRecord)

admin.site.register(ResumeAnalysis)
admin.site.register(RoadmapGoal)
admin.site.register(InterviewAttempt)
admin.site.register(JobVerification)
admin.site.register(MentorRequest)

@admin.register(InterviewQuestion)
class IQAdmin(admin.ModelAdmin):
    list_display = ['question', 'company', 'category', 'difficulty', 'topic']
    list_filter = ['category', 'difficulty']

@admin.register(SalaryData)
class SalaryAdmin(admin.ModelAdmin):
    list_display = ['role', 'company', 'avg_salary', 'experience_years']

@admin.register(MentorProfile)
class MentorAdmin(admin.ModelAdmin):
    list_display = ['user', 'company', 'role', 'available', 'sessions_done']

@admin.register(PlacementRecord)
class PlacementAdmin(admin.ModelAdmin):
    list_display = ['college', 'company', 'package_lpa', 'year']
    list_filter = ['college', 'year']