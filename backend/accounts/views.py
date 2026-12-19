
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.utils import timezone

from .forms import StudentRegistrationForm
from .models import LoginActivity
from notes.models import Subject


# Student Registration
def register(request):

    if request.method == 'POST':
        form = StudentRegistrationForm(request.POST)

        if form.is_valid():
            form.save()

            messages.success(
                request,
                'Registration successful! You can now log in.'
            )

            return redirect('login')

    else:
        form = StudentRegistrationForm()

    return render(
        request,
        'accounts/register.html',
        {'form': form}
    )


# Student Login
def student_login(request):

    if request.method == 'POST':

        identifier = request.POST.get('identifier')
        password = request.POST.get('password')

        student = authenticate(
            request,
            username=identifier,
            password=password
        )

        if student is not None:
            auth_login(request, student)

            LoginActivity.objects.create(
                student=student,
                session_key=request.session.session_key
            )

            return redirect('dashboard')

        messages.error(
            request,
            'Invalid email/USN or password.'
        )

    return render(request, 'accounts/login.html')


# Student Dashboard
@login_required
def dashboard(request):

    syllabus = request.GET.get('syllabus', '')
    branch = request.GET.get('branch', '')
    semester = request.GET.get('semester', '')

    subjects = Subject.objects.none()

    if syllabus and branch and semester:

        subjects = Subject.objects.filter(
            syllabus=syllabus,
            branch=branch,
            semester=semester
        ).order_by('name')

    branches = [
        'Computer Science and Engineering',
        'Artificial Intelligence and Machine Learning',
        'Artificial Intelligence and Data Science',
        'Information Science and Engineering',
        'Electronics and Communication Engineering',
        'Electrical and Electronics Engineering',
        'Mechanical Engineering',
        'Civil Engineering',
        'VLSI Design and Technology',
    ]

    semesters = range(1, 9)

    return render(
        request,
        'accounts/dashboard.html',
        {
            'subjects': subjects,
            'syllabus': syllabus,
            'branch': branch,
            'semester': semester,
            'branches': branches,
            'semesters': semesters,
        }
    )


# Student Logout
@login_required
def student_logout(request):

    activity = LoginActivity.objects.filter(
        student=request.user,
        logout_at__isnull=True
    ).order_by('-login_at').first()

    if activity:
        activity.logout_at = timezone.now()
        activity.save(update_fields=['logout_at'])

    auth_logout(request)

    return redirect('login')
