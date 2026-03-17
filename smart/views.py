from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Max, Min
from jobs.models import Job, Application
from profiles.models import Skill, Experience
from courses.models import Course
from .models import (
    ResumeAnalysis, RoadmapGoal, InterviewQuestion,
    InterviewAttempt, SalaryData, JobVerification,
    MentorProfile, MentorRequest, PlacementRecord
)
import json

# ─── SKILL GAP ANALYZER ───────────────────────────────────────────────────────

@login_required
def skill_gap(request, pk):
    job = get_object_or_404(Job, pk=pk)
    user_skills = [s.name.lower().strip() for s in request.user.skills.all()]
    job_skills = [s.lower().strip() for s in job.skills_list]

    matched = [s for s in job_skills if any(s in us or us in s for us in user_skills)]
    missing = [s for s in job_skills if s not in matched]
    match_percent = round((len(matched) / len(job_skills) * 100)) if job_skills else 0

    recommended_courses = []
    for skill in missing:
        course = Course.objects.filter(tags__icontains=skill, is_active=True).first()
        if course:
            recommended_courses.append({'skill': skill, 'course': course})

    return render(request, 'smart/skill_gap.html', {
        'job': job,
        'matched': matched,
        'missing': missing,
        'match_percent': match_percent,
        'recommended_courses': recommended_courses,
    })

# ─── RESUME ROASTER ───────────────────────────────────────────────────────────

@login_required
def resume_roaster(request):
    analysis = ResumeAnalysis.objects.filter(user=request.user).order_by('-analyzed_at').first()
    if request.method == 'POST':
        resume_text = request.POST.get('resume_text', '')
        issues = []
        suggestions = []
        score = 100

        # Check length
        words = len(resume_text.split())
        if words < 100:
            issues.append('Resume is too short. Aim for at least 300-500 words.')
            score -= 20
        elif words > 800:
            issues.append('Resume is too long. Keep it under 1 page (400-600 words).')
            score -= 10

        # Check contact info
        if '@' not in resume_text:
            issues.append('No email address found. Always include your email.')
            score -= 15
        if 'github' not in resume_text.lower() and 'linkedin' not in resume_text.lower():
            issues.append('No GitHub or LinkedIn profile found. Add them — employers always check.')
            score -= 10
            suggestions.append('Add your GitHub profile link. Even 2-3 projects make a big difference.')

        # Check sections
        sections = ['education', 'experience', 'project', 'skill']
        for section in sections:
            if section not in resume_text.lower():
                issues.append(f'Missing "{section.title()}" section. This is a must-have.')
                score -= 10

        # Check action verbs
        weak_words = ['responsible for', 'worked on', 'helped with', 'assisted in']
        strong_words = ['built', 'developed', 'designed', 'led', 'created', 'improved', 'reduced', 'increased']
        has_weak = any(w in resume_text.lower() for w in weak_words)
        has_strong = any(w in resume_text.lower() for w in strong_words)
        if has_weak:
            issues.append('Weak action verbs found. Replace "responsible for" with "built", "led", "developed".')
            score -= 10
        if not has_strong:
            suggestions.append('Use strong action verbs: built, developed, designed, led, created, improved.')

        # Check numbers/metrics
        has_numbers = any(char.isdigit() for char in resume_text)
        if not has_numbers:
            issues.append('No numbers or metrics found. Quantify your achievements — "improved performance by 30%".')
            score -= 15
            suggestions.append('Add metrics: "Built app with 500+ users", "Reduced load time by 40%".')

        # Check for keywords
        tech_keywords = ['python', 'java', 'javascript', 'react', 'django', 'sql', 'machine learning', 'data']
        has_tech = any(k in resume_text.lower() for k in tech_keywords)
        if not has_tech:
            suggestions.append('Add technical skills section with relevant technologies for your field.')

        # ATS Check
        if len(resume_text) > 0 and resume_text.count('\n') < 5:
            issues.append('Resume may not be ATS-friendly. Use clear section headers and bullet points.')
            score -= 10

        if not issues:
            suggestions.append('Great resume! Consider adding a brief summary/objective at the top.')

        score = max(0, score)

        analysis = ResumeAnalysis.objects.create(
            user=request.user,
            resume_text=resume_text,
            score=score,
            issues=issues,
            suggestions=suggestions
        )
        messages.success(request, 'Resume analyzed!')
        return redirect('resume_roaster')

    return render(request, 'smart/resume_roaster.html', {'analysis': analysis})

# ─── 90 DAY ROADMAP ───────────────────────────────────────────────────────────

ROADMAP_DATA = {
    'software engineer': {
        'weeks': [
            {'week': '1-2', 'title': 'Programming Fundamentals', 'tasks': ['Master Python or Java basics', 'Practice 20 problems on LeetCode', 'Learn Git and GitHub']},
            {'week': '3-4', 'title': 'Data Structures & Algorithms', 'tasks': ['Arrays, Linked Lists, Stacks, Queues', 'Sorting and Searching algorithms', 'Solve 30 DSA problems']},
            {'week': '5-6', 'title': 'Web Development Basics', 'tasks': ['Learn HTML, CSS, JavaScript', 'Build a portfolio website', 'Deploy on GitHub Pages']},
            {'week': '7-8', 'title': 'Backend Development', 'tasks': ['Learn Django or Node.js', 'Build a REST API', 'Connect to a database']},
            {'week': '9-10', 'title': 'Build Projects', 'tasks': ['Build 2 complete projects', 'Push everything to GitHub', 'Write README files']},
            {'week': '11-12', 'title': 'Apply & Interview Prep', 'tasks': ['Apply to 20 companies', 'Practice mock interviews', 'Prepare HR answers']},
        ]
    },
    'data scientist': {
        'weeks': [
            {'week': '1-2', 'title': 'Python & Math Basics', 'tasks': ['Learn Python thoroughly', 'Statistics and Probability basics', 'Linear Algebra fundamentals']},
            {'week': '3-4', 'title': 'Data Analysis', 'tasks': ['Master Pandas and NumPy', 'Data visualization with Matplotlib', 'Exploratory Data Analysis on 3 datasets']},
            {'week': '5-6', 'title': 'Machine Learning', 'tasks': ['Supervised learning algorithms', 'Scikit-learn library', 'Build your first ML model']},
            {'week': '7-8', 'title': 'Advanced ML', 'tasks': ['Neural Networks basics', 'TensorFlow or PyTorch intro', 'Kaggle competition entry']},
            {'week': '9-10', 'title': 'Projects', 'tasks': ['Complete 2 end-to-end ML projects', 'Deploy a model as an API', 'Document on GitHub']},
            {'week': '11-12', 'title': 'Apply', 'tasks': ['Apply to data roles', 'Practice case studies', 'Prepare portfolio presentation']},
        ]
    },
    'frontend developer': {
        'weeks': [
            {'week': '1-2', 'title': 'HTML & CSS Mastery', 'tasks': ['Advanced HTML5 elements', 'CSS Flexbox and Grid', 'Build 3 responsive layouts']},
            {'week': '3-4', 'title': 'JavaScript', 'tasks': ['ES6+ JavaScript', 'DOM manipulation', 'Fetch API and async/await']},
            {'week': '5-6', 'title': 'React.js', 'tasks': ['React components and hooks', 'State management basics', 'Build a React app']},
            {'week': '7-8', 'title': 'Tools & Ecosystem', 'tasks': ['npm, Webpack, Vite', 'Git workflow', 'Testing basics']},
            {'week': '9-10', 'title': 'Portfolio Projects', 'tasks': ['Build 3 impressive UI projects', 'Make them mobile responsive', 'Deploy online']},
            {'week': '11-12', 'title': 'Apply', 'tasks': ['Apply to frontend roles', 'Practice UI challenges', 'Prepare for technical interviews']},
        ]
    },
    'default': {
        'weeks': [
            {'week': '1-2', 'title': 'Assess & Plan', 'tasks': ['List your current skills', 'Research job requirements', 'Identify top 3 skill gaps']},
            {'week': '3-4', 'title': 'Core Skills', 'tasks': ['Start learning missing skill 1', 'Complete an online course', 'Practice daily for 2 hours']},
            {'week': '5-6', 'title': 'Skill Building', 'tasks': ['Learn missing skill 2', 'Build a small project', 'Join relevant communities']},
            {'week': '7-8', 'title': 'Projects', 'tasks': ['Build a portfolio project', 'Contribute to open source', 'Document your work']},
            {'week': '9-10', 'title': 'Resume & Profile', 'tasks': ['Update resume with new skills', 'Optimize LinkedIn', 'Get resume reviewed']},
            {'week': '11-12', 'title': 'Apply & Interview', 'tasks': ['Apply to 20+ companies', 'Practice mock interviews', 'Follow up on applications']},
        ]
    }
}

@login_required
def roadmap_generator(request):
    roadmaps = RoadmapGoal.objects.filter(user=request.user).order_by('-created_at')
    if request.method == 'POST':
        target_role = request.POST.get('target_role', '').strip()
        target_company = request.POST.get('target_company', '').strip()
        user_skills = [s.name for s in request.user.skills.all()]

        role_key = target_role.lower()
        roadmap_template = None
        for key in ROADMAP_DATA:
            if key in role_key:
                roadmap_template = ROADMAP_DATA[key]
                break
        if not roadmap_template:
            roadmap_template = ROADMAP_DATA['default']

        roadmap = RoadmapGoal.objects.create(
            user=request.user,
            target_role=target_role,
            target_company=target_company,
            current_skills=', '.join(user_skills),
            roadmap_data=roadmap_template
        )
        messages.success(request, f'90-day roadmap created for {target_role}!')
        return redirect('view_roadmap', pk=roadmap.pk)

    return render(request, 'smart/roadmap_generator.html', {'roadmaps': roadmaps})

@login_required
def view_roadmap(request, pk):
    roadmap = get_object_or_404(RoadmapGoal, pk=pk, user=request.user)
    return render(request, 'smart/view_roadmap.html', {'roadmap': roadmap})

# ─── INTERVIEW WAR ROOM ───────────────────────────────────────────────────────

@login_required
def interview_warroom(request):
    companies = InterviewQuestion.objects.values_list('company', flat=True).distinct()
    topics = InterviewQuestion.objects.values_list('topic', flat=True).distinct()
    return render(request, 'smart/interview_warroom.html', {
        'companies': companies,
        'topics': topics,
    })

@login_required
def interview_practice(request):
    company = request.GET.get('company', '')
    topic = request.GET.get('topic', '')
    category = request.GET.get('category', '')

    questions = InterviewQuestion.objects.all()
    if company:
        questions = questions.filter(company__icontains=company)
    if topic:
        questions = questions.filter(topic__icontains=topic)
    if category:
        questions = questions.filter(category=category)
    questions = questions[:10]

    if request.method == 'POST':
        score = 0
        total = questions.count()
        feedback = []
        for q in questions:
            user_ans = request.POST.get(f'q_{q.id}', '').strip().lower()
            is_good = len(user_ans) > 20
            if is_good:
                score += 1
            feedback.append({
                'question': q.question,
                'user_answer': user_ans,
                'model_answer': q.answer,
                'is_good': is_good,
            })
        attempt = InterviewAttempt.objects.create(
            user=request.user,
            company=company or 'General',
            role=topic or 'General',
            score=score,
            total=total,
            feedback=feedback
        )
        return redirect('interview_result', pk=attempt.pk)

    return render(request, 'smart/interview_practice.html', {
        'questions': questions,
        'company': company,
        'topic': topic,
    })

@login_required
def interview_result(request, pk):
    attempt = get_object_or_404(InterviewAttempt, pk=pk, user=request.user)
    return render(request, 'smart/interview_result.html', {'attempt': attempt})

# ─── SALARY TRUTH METER ───────────────────────────────────────────────────────
@login_required
def salary_meter(request):
    role = request.GET.get('role', '')
    salary_data = None
    all_roles = SalaryData.objects.values_list('role', flat=True).distinct()
    if role:
        salary_data = SalaryData.objects.filter(role__icontains=role).first()
    return render(request, 'smart/salary_meter.html', {
        'salary_data': salary_data,
        'role': role,
        'all_roles': all_roles,
    })
def salary_meter(request):
    role = request.GET.get('role', '')
    salary_data = None
    all_roles = SalaryData.objects.values_list('role', flat=True).distinct()

    if role:
        salary_data = SalaryData.objects.filter(role__icontains=role).first()

    return render(request, 'smart/salary_meter.html', {
        'salary_data': salary_data,
        'role': role,
        'all_roles': all_roles,
    })

# ─── FAKE JOB DETECTOR ────────────────────────────────────────────────────────

@login_required
def fake_job_detector(request):
    jobs = Job.objects.filter(status='active').order_by('-created_at')
    job_list = []
    for job in jobs:
        verification, created = JobVerification.objects.get_or_create(
            job=job,
            defaults={'trust_score': _calculate_trust_score(job)}
        )
        job_list.append({'job': job, 'verification': verification})
    return render(request, 'smart/fake_job_detector.html', {'job_list': job_list})
@login_required
def fake_job_detector(request):
    jobs = Job.objects.filter(status='active').order_by('-created_at')
    job_list = []
    for job in jobs:
        verification, created = JobVerification.objects.get_or_create(
            job=job,
            defaults={'trust_score': _calculate_trust_score(job)}
        )
        job_list.append({'job': job, 'verification': verification})

    return render(request, 'smart/fake_job_detector.html', {'job_list': job_list})

def _calculate_trust_score(job):
    score = 50
    flags = []
    if job.company_logo:
        score += 10
    if job.salary_min and job.salary_max:
        score += 10
        if job.salary_max > 200:
            score -= 20
            flags.append('Unrealistically high salary')
    if job.deadline:
        score += 5
    if len(job.description) > 200:
        score += 10
    if len(job.requirements) > 100:
        score += 5
    if job.posted_by:
        score += 10
    suspicious_words = ['urgent', 'guaranteed', 'no experience needed', 'work from home earn']
    for word in suspicious_words:
        if word in job.description.lower() or word in job.title.lower():
            score -= 15
            flags.append(f'Suspicious phrase: "{word}"')
    return min(100, max(0, score))

@login_required
def report_job(request, pk):
    job = get_object_or_404(Job, pk=pk)
    verification, _ = JobVerification.objects.get_or_create(job=job)
    verification.reports += 1
    verification.trust_score = max(0, verification.trust_score - 10)
    flags = verification.flags or []
    flags.append(f'Reported by user {request.user.username}')
    verification.flags = flags
    verification.save()
    messages.warning(request, 'Job reported. Thank you for keeping the platform safe.')
    return redirect('fake_job_detector')

# ─── MENTOR CONNECT ───────────────────────────────────────────────────────────


@login_required
def mentor_connect(request):
    mentors_raw = MentorProfile.objects.filter(available=True)
    # Split expertise in Python, not in template
    mentors = []
    for mentor in mentors_raw:
        mentors.append({
            'mentor': mentor,
            'expertise_list': [s.strip() for s in mentor.expertise.split(',') if s.strip()]
        })
    my_requests = MentorRequest.objects.filter(student=request.user)
    return render(request, 'smart/mentor_connect.html', {
        'mentors': mentors,
        'my_requests': my_requests,
    })
@login_required
def request_mentor(request, pk):
    mentor = get_object_or_404(MentorProfile, pk=pk)
    if request.method == 'POST':
        message = request.POST.get('message', '')
        MentorRequest.objects.create(
            student=request.user,
            mentor=mentor,
            message=message
        )
        messages.success(request, f'Request sent to {mentor.user.get_full_name()}!')
        return redirect('mentor_connect')
    return render(request, 'smart/request_mentor.html', {'mentor': mentor})
# ─── PLACEMENT LEADERBOARD ────────────────────────────────────────────────────
def placement_leaderboard(request):
    from django.db.models import Avg, Max, Sum
    leaderboard = PlacementRecord.objects.values('college').annotate(
        avg_package=Avg('package_lpa'),
        max_package=Max('package_lpa'),
        total_placed=Sum('students_placed'),
    ).order_by('-avg_package')
    recent_records = PlacementRecord.objects.order_by('-year', '-package_lpa')[:20]
    return render(request, 'smart/placement_leaderboard.html', {
        'leaderboard': leaderboard,
        'recent_records': recent_records,
    })
def placement_leaderboard(request):
    from django.db.models import Avg, Max, Count, Sum
    leaderboard = PlacementRecord.objects.values('college').annotate(
        avg_package=Avg('package_lpa'),
        max_package=Max('package_lpa'),
        total_placed=Sum('students_placed'),
    ).order_by('-avg_package')

    recent_records = PlacementRecord.objects.order_by('-year', '-package_lpa')[:20]
    return render(request, 'smart/placement_leaderboard.html', {
        'leaderboard': leaderboard,
        'recent_records': recent_records,
    })

# ─── SMART DASHBOARD ──────────────────────────────────────────────────────────

@login_required
def smart_dashboard(request):
    user = request.user
    skills = user.skills.all()
    applications = Application.objects.filter(applicant=user)
    resume_analysis = ResumeAnalysis.objects.filter(user=user).order_by('-analyzed_at').first()
    roadmaps = RoadmapGoal.objects.filter(user=user, is_active=True)
    interview_attempts = InterviewAttempt.objects.filter(user=user).order_by('-attempted_at')[:5]

    # Calculate profile completeness
    profile_score = 0
    profile_tips = []
    try:
        p = user.userprofile
        if p.bio: profile_score += 15
        else: profile_tips.append('Add a bio')
        if p.profile_picture: profile_score += 10
        else: profile_tips.append('Upload a profile picture')
        if p.phone: profile_score += 5
        else: profile_tips.append('Add your phone number')
        if p.linkedin: profile_score += 10
        else: profile_tips.append('Add LinkedIn profile')
        if p.github: profile_score += 10
        else: profile_tips.append('Add GitHub profile')
        if p.location: profile_score += 5
        else: profile_tips.append('Add your location')
    except:
        profile_tips.append('Complete your basic profile')

    if skills.count() >= 3: profile_score += 15
    else: profile_tips.append('Add at least 3 skills')
    if user.experiences.count() >= 1: profile_score += 15
    else: profile_tips.append('Add work experience or internships')
    if user.education.count() >= 1: profile_score += 10
    else: profile_tips.append('Add your education')
    try:
        if user.resume: profile_score += 5
    except:
        profile_tips.append('Upload your resume')

    return render(request, 'smart/smart_dashboard.html', {
        'profile_score': profile_score,
        'profile_tips': profile_tips[:3],
        'resume_analysis': resume_analysis,
        'roadmaps': roadmaps,
        'interview_attempts': interview_attempts,
        'applications': applications,
        'skills_count': skills.count(),
    })