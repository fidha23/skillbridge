from django.db import models
from django.contrib.auth.models import User

DIFFICULTY = [('beginner','Beginner'),('intermediate','Intermediate'),('advanced','Advanced')]

class Course(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    instructor = models.CharField(max_length=100)
    duration = models.CharField(max_length=50)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY)
    thumbnail = models.ImageField(upload_to='course_thumbnails/', blank=True, null=True)
    url = models.URLField(blank=True)
    is_free = models.BooleanField(default=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    enrollments = models.ManyToManyField(User, related_name='enrolled_courses', blank=True)
    tags = models.CharField(max_length=300, blank=True)
    def __str__(self): return self.title

class MockTest(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    duration_minutes = models.IntegerField(default=30)
    total_questions = models.IntegerField(default=10)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY)
    topic = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return self.title

class Question(models.Model):
    test = models.ForeignKey(MockTest, on_delete=models.CASCADE, related_name='questions')
    question_text = models.TextField()
    option_a = models.CharField(max_length=300)
    option_b = models.CharField(max_length=300)
    option_c = models.CharField(max_length=300)
    option_d = models.CharField(max_length=300)
    correct_answer = models.CharField(max_length=1,
        choices=[('A','A'),('B','B'),('C','C'),('D','D')])
    explanation = models.TextField(blank=True)
    def __str__(self): return self.question_text[:60]

class TestAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    test = models.ForeignKey(MockTest, on_delete=models.CASCADE)
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    completed_at = models.DateTimeField(auto_now_add=True)
    answers = models.JSONField(default=dict)
    def __str__(self): return f"{self.user.username} - {self.test.title}"
    @property
    def percentage(self):
        return round((self.score / self.total * 100), 1) if self.total > 0 else 0

class SkillChallenge(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField()
    language = models.CharField(max_length=50)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY)
    problem_statement = models.TextField()
    sample_input = models.TextField(blank=True)
    sample_output = models.TextField(blank=True)
    hints = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    def __str__(self): return self.title