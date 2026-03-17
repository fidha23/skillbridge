from django.db import models
from django.contrib.auth.models import User
from jobs.models import Job

class ResumeAnalysis(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='resume_analyses')
    resume_text = models.TextField(blank=True)
    score = models.IntegerField(default=0)
    issues = models.JSONField(default=list)
    suggestions = models.JSONField(default=list)
    analyzed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Resume Analysis - {self.score}/100"

class RoadmapGoal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='roadmaps')
    target_role = models.CharField(max_length=200)
    target_company = models.CharField(max_length=200, blank=True)
    current_skills = models.TextField(blank=True)
    missing_skills = models.TextField(blank=True)
    roadmap_data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.user.username} → {self.target_role}"

class InterviewQuestion(models.Model):
    CATEGORY_CHOICES = [
        ('technical', 'Technical'),
        ('hr', 'HR'),
        ('aptitude', 'Aptitude'),
        ('coding', 'Coding'),
    ]
    company = models.CharField(max_length=200, blank=True)
    role = models.CharField(max_length=200)
    question = models.TextField()
    answer = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    difficulty = models.CharField(max_length=20, choices=[
        ('easy','Easy'),('medium','Medium'),('hard','Hard')
    ])
    topic = models.CharField(max_length=100)

    def __str__(self):
        return self.question[:80]

class InterviewAttempt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    score = models.IntegerField(default=0)
    total = models.IntegerField(default=0)
    feedback = models.JSONField(default=list)
    attempted_at = models.DateTimeField(auto_now_add=True)

    @property
    def percentage(self):
        return round((self.score / self.total * 100), 1) if self.total > 0 else 0

class SalaryData(models.Model):
    role = models.CharField(max_length=200)
    company = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=100, default='Kerala')
    min_salary = models.IntegerField()
    max_salary = models.IntegerField()
    avg_salary = models.IntegerField()
    experience_years = models.IntegerField(default=0)
    skills_for_higher = models.TextField(blank=True)
    source = models.CharField(max_length=200, blank=True)

    def __str__(self):
        return f"{self.role} - ₹{self.avg_salary}k"

class JobVerification(models.Model):
    job = models.OneToOneField(Job, on_delete=models.CASCADE, related_name='verification')
    is_verified = models.BooleanField(default=False)
    trust_score = models.IntegerField(default=50)
    verified_at = models.DateTimeField(null=True, blank=True)
    flags = models.JSONField(default=list)
    reports = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.job.title} - Trust: {self.trust_score}"

class MentorProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='mentor_profile')
    college = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    role = models.CharField(max_length=200)
    graduation_year = models.IntegerField()
    expertise = models.CharField(max_length=300)
    available = models.BooleanField(default=True)
    sessions_done = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.company}"

class MentorRequest(models.Model):
    STATUS = [('pending','Pending'),('accepted','Accepted'),('completed','Completed'),('rejected','Rejected')]
    student = models.ForeignKey(User, on_delete=models.CASCADE, related_name='mentor_requests')
    mentor = models.ForeignKey(MentorProfile, on_delete=models.CASCADE)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)

class PlacementRecord(models.Model):
    college = models.CharField(max_length=200)
    year = models.IntegerField()
    company = models.CharField(max_length=200)
    package_lpa = models.DecimalField(max_digits=5, decimal_places=2)
    role = models.CharField(max_length=200)
    students_placed = models.IntegerField(default=1)

    def __str__(self):
        return f"{self.college} - {self.company} {self.year}"