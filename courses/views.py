from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Course, MockTest, Question, TestAttempt, SkillChallenge

@login_required
def courses_home(request):
    courses = Course.objects.filter(is_active=True).order_by('-created_at')
    mock_tests = MockTest.objects.filter(is_active=True)
    challenges = SkillChallenge.objects.filter(is_active=True)
    return render(request, 'courses/courses_home.html', {
        'courses': courses,
        'mock_tests': mock_tests,
        'challenges': challenges
    })

@login_required
def enroll_course(request, pk):
    course = get_object_or_404(Course, pk=pk)
    course.enrollments.add(request.user)
    messages.success(request, f'Enrolled in {course.title}!')
    return redirect('courses_home')

@login_required
def take_test(request, pk):
    test = get_object_or_404(MockTest, pk=pk)
    questions = test.questions.all()
    if request.method == 'POST':
        answers = {}
        score = 0
        for q in questions:
            ans = request.POST.get(f'q_{q.id}', '')
            answers[str(q.id)] = ans
            if ans == q.correct_answer:
                score += 1
        attempt = TestAttempt.objects.create(
            user=request.user, test=test,
            score=score, total=questions.count(), answers=answers
        )
        messages.success(request, f'Test done! Score: {score}/{questions.count()}')
        return redirect('test_result', pk=attempt.pk)
    return render(request, 'courses/take_test.html', {'test': test, 'questions': questions})

@login_required
def test_result(request, pk):
    attempt = get_object_or_404(TestAttempt, pk=pk, user=request.user)
    questions = attempt.test.questions.all()
    results = [
        {
            'question': q,
            'user_answer': attempt.answers.get(str(q.id), ''),
            'is_correct': attempt.answers.get(str(q.id), '') == q.correct_answer
        }
        for q in questions
    ]
    return render(request, 'courses/test_result.html', {'attempt': attempt, 'results': results})

@login_required
def skill_challenges(request):
    challenges = SkillChallenge.objects.filter(is_active=True)
    return render(request, 'courses/skill_challenges.html', {'challenges': challenges})