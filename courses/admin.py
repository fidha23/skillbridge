from django.contrib import admin
from .models import Course, MockTest, Question, TestAttempt, SkillChallenge

admin.site.register(Course)
admin.site.register(SkillChallenge)
admin.site.register(TestAttempt)

@admin.register(MockTest)
class MockTestAdmin(admin.ModelAdmin):
    list_display = ['title', 'topic', 'difficulty', 'total_questions']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['test', 'question_text']
