from django.db import models
from django.contrib.auth.models import User

JOB_TYPES = [
    ('experienced', 'Experienced'),
    ('fresher', 'Fresher / Entry Level'),
    ('internship', 'Internship'),
]

class Job(models.Model):
    title = models.CharField(max_length=200)
    company = models.CharField(max_length=200)
    location = models.CharField(max_length=200)
    job_type = models.CharField(max_length=20, choices=JOB_TYPES)
    description = models.TextField()
    requirements = models.TextField()
    skills_required = models.CharField(max_length=500)
    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)
    experience_years = models.IntegerField(default=0)
    deadline = models.DateField(null=True, blank=True)
    status = models.CharField(max_length=10,
        choices=[('active','Active'),('closed','Closed'),('draft','Draft')],
        default='active')
    posted_by = models.ForeignKey(User, on_delete=models.SET_NULL,
        null=True, related_name='posted_jobs')
    created_at = models.DateTimeField(auto_now_add=True)
    company_logo = models.ImageField(upload_to='company_logos/', blank=True, null=True)

    def __str__(self):
        return f"{self.title} at {self.company}"

    @property
    def skills_list(self):
        return [s.strip() for s in self.skills_required.split(',')]

class Application(models.Model):
    STATUS_CHOICES = [
        ('applied','Applied'), ('reviewing','Reviewing'),
        ('shortlisted','Shortlisted'), ('rejected','Rejected'), ('hired','Hired'),
    ]
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ('job', 'applicant')

    def __str__(self):
        return f"{self.applicant.username} → {self.job.title}"