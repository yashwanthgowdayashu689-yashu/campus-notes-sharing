
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required

from .forms import StudentRegistrationForm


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
            return redirect('dashboard')

        messages.error(
            request,
            'Invalid email/USN or password.'
        )

    return render(request, 'accounts/login.html')


# Student Dashboard
@login_required
def dashboard(request):

    return render(
        request,
        'accounts/dashboard.html'
    )


# Student Logout
def student_logout(request):

    auth_logout(request)

    return redirect('login')
