from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from accounts.models import UserProfile
from accounts.forms import UserUpdateForm, ProfileUpdateForm
from .models import Skill, Experience, Education, Certificate, Achievement, Resume
from .forms import SkillForm, ExperienceForm, EducationForm, CertificateForm, AchievementForm, ResumeForm

@login_required
def profile_view(request):
    user = request.user
    profile, _ = UserProfile.objects.get_or_create(user=user)
    context = {
        'profile': profile,
        'skills': user.skills.all(),
        'experiences': user.experiences.all().order_by('-start_date'),
        'education': user.education.all().order_by('-start_year'),
        'certificates': user.certificates.all().order_by('-issue_date'),
        'achievements': user.achievements.all().order_by('-date'),
        'resume': Resume.objects.filter(user=user).first(),
    }
    return render(request, 'profiles/profile.html', context)

@login_required
def edit_profile(request):
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        u_form = UserUpdateForm(request.POST, instance=request.user)
        p_form = ProfileUpdateForm(request.POST, request.FILES, instance=profile)
        if u_form.is_valid() and p_form.is_valid():
            u_form.save(); p_form.save()
            messages.success(request, 'Profile updated!')
            return redirect('profile')
    else:
        u_form = UserUpdateForm(instance=request.user)
        p_form = ProfileUpdateForm(instance=profile)
    return render(request, 'profiles/edit_profile.html', {'u_form': u_form, 'p_form': p_form})

@login_required
def add_skill(request):
    if request.method == 'POST':
        form = SkillForm(request.POST)
        if form.is_valid():
            s = form.save(commit=False); s.user = request.user; s.save()
            messages.success(request, 'Skill added!'); return redirect('profile')
    else:
        form = SkillForm()
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Add Skill'})

@login_required
def delete_skill(request, pk):
    get_object_or_404(Skill, pk=pk, user=request.user).delete()
    messages.success(request, 'Skill removed.'); return redirect('profile')

@login_required
def add_experience(request):
    if request.method == 'POST':
        form = ExperienceForm(request.POST)
        if form.is_valid():
            e = form.save(commit=False); e.user = request.user; e.save()
            messages.success(request, 'Experience added!'); return redirect('profile')
    else:
        form = ExperienceForm()
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Add Experience'})

@login_required
def delete_experience(request, pk):
    get_object_or_404(Experience, pk=pk, user=request.user).delete()
    messages.success(request, 'Experience removed.'); return redirect('profile')

@login_required
def add_education(request):
    if request.method == 'POST':
        form = EducationForm(request.POST)
        if form.is_valid():
            e = form.save(commit=False); e.user = request.user; e.save()
            messages.success(request, 'Education added!'); return redirect('profile')
    else:
        form = EducationForm()
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Add Education'})

@login_required
def delete_education(request, pk):
    get_object_or_404(Education, pk=pk, user=request.user).delete()
    messages.success(request, 'Education removed.'); return redirect('profile')

@login_required
def add_certificate(request):
    if request.method == 'POST':
        form = CertificateForm(request.POST, request.FILES)
        if form.is_valid():
            c = form.save(commit=False); c.user = request.user; c.save()
            messages.success(request, 'Certificate added!'); return redirect('profile')
    else:
        form = CertificateForm()
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Add Certificate'})

@login_required
def delete_certificate(request, pk):
    get_object_or_404(Certificate, pk=pk, user=request.user).delete()
    messages.success(request, 'Certificate removed.'); return redirect('profile')

@login_required
def add_achievement(request):
    if request.method == 'POST':
        form = AchievementForm(request.POST)
        if form.is_valid():
            a = form.save(commit=False); a.user = request.user; a.save()
            messages.success(request, 'Achievement added!'); return redirect('profile')
    else:
        form = AchievementForm()
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Add Achievement'})

@login_required
def delete_achievement(request, pk):
    get_object_or_404(Achievement, pk=pk, user=request.user).delete()
    messages.success(request, 'Achievement removed.'); return redirect('profile')

@login_required
def upload_resume(request):
    resume = Resume.objects.filter(user=request.user).first()
    if request.method == 'POST':
        form = ResumeForm(request.POST, request.FILES, instance=resume)
        if form.is_valid():
            r = form.save(commit=False); r.user = request.user; r.save()
            messages.success(request, 'Resume uploaded!'); return redirect('profile')
    else:
        form = ResumeForm(instance=resume)
    return render(request, 'profiles/add_item.html', {'form': form, 'title': 'Upload Resume'})