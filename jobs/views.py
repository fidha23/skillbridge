from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Job, Application
from courses.models import Course, MockTest

def home(request):
    # Home is public — but shows different content based on login
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'jobs/home.html', {})

@login_required
def dashboard(request):
    user = request.user
    my_applications = Application.objects.filter(applicant=user).select_related('job').order_by('-applied_at')
    recent_jobs = Job.objects.filter(status='active').order_by('-created_at')[:4]
    courses = Course.objects.filter(is_active=True)[:4]
    mock_tests = MockTest.objects.filter(is_active=True)[:3]
    return render(request, 'jobs/dashboard.html', {
        'my_applications': my_applications,
        'recent_jobs': recent_jobs,
        'courses': courses,
        'mock_tests': mock_tests,
    })

@login_required
def job_list(request, job_type=None):
    jobs = Job.objects.filter(status='active')
    if job_type:
        jobs = jobs.filter(job_type=job_type)
    query = request.GET.get('q', '')
    location = request.GET.get('location', '')
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(company__icontains=query) |
            Q(skills_required__icontains=query)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)
    jobs = jobs.order_by('-created_at')
    type_labels = {
        'experienced': 'Experienced Professionals',
        'fresher': 'Freshers & Entry Level',
        'internship': 'Internships'
    }
    return render(request, 'jobs/job_list.html', {
        'jobs': jobs,
        'job_type': job_type,
        'type_label': type_labels.get(job_type, 'All Jobs'),
        'query': query,
        'location': location,
    })

@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    has_applied = Application.objects.filter(job=job, applicant=request.user).exists()
    return render(request, 'jobs/job_detail.html', {'job': job, 'has_applied': has_applied})

@login_required
def apply_job(request, pk):
    job = get_object_or_404(Job, pk=pk, status='active')
    if Application.objects.filter(job=job, applicant=request.user).exists():
        messages.warning(request, 'You already applied for this job.')
        return redirect('job_detail', pk=pk)
    if request.method == 'POST':
        cover_letter = request.POST.get('cover_letter', '')
        Application.objects.create(job=job, applicant=request.user, cover_letter=cover_letter)
        messages.success(request, f'Successfully applied for {job.title}!')
        return redirect('dashboard')
    return render(request, 'jobs/apply.html', {'job': job})