
import re

from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import (
    authenticate,
    login as auth_login,
    logout as auth_logout,
    get_user_model,
)
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.utils import timezone

from .forms import StudentRegistrationForm
from .models import LoginActivity
from notes.models import Subject

from core.sms_service import send_login_otp, verify_login_otp


Student = get_user_model()


# --------------------------------------------------
# STUDENT REGISTRATION
# --------------------------------------------------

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


# --------------------------------------------------
# STUDENT LOGIN - STEP 1
# PASSWORD AUTHENTICATION AND OTP SENDING
# --------------------------------------------------

def student_login(request):

    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':

        identifier = request.POST.get(
            'identifier', ''
        ).strip()

        password = request.POST.get(
            'password', ''
        )

        student = authenticate(
            request,
            username=identifier,
            password=password
        )

        if student is not None:

            # Get registered phone number
            phone = (
                getattr(student, 'phone_number', '')
                or getattr(student, 'phone', '')
            )

            phone = re.sub(r'\D', '', str(phone))

            # Validate Indian mobile number
            if not re.fullmatch(r'[6-9]\d{9}', phone):

                messages.error(
                    request,
                    'Your registered mobile number is invalid. '
                    'Please contact the administrator.'
                )

                return redirect('login')

            try:

                # Send OTP through MSG91
                send_login_otp(phone)

                # Store temporary verification information
                request.session['pending_otp_user_id'] = student.pk

                request.session['pending_otp_backend'] = student.backend

                request.session['pending_otp_phone'] = phone

                request.session['otp_attempts'] = 0

                # Verification session expires after 5 minutes
                request.session.set_expiry(300)

                messages.success(
                    request,
                    'OTP sent successfully to your registered mobile number.'
                )

                return redirect('verify_login_otp')

            except Exception:

                messages.error(
                    request,
                    'Unable to send OTP. Please try again later.'
                )

                return redirect('login')

        else:

            messages.error(
                request,
                'Invalid email/USN or password.'
            )

    return render(
        request,
        'accounts/login.html'
    )


# --------------------------------------------------
# STUDENT LOGIN - STEP 2
# SMS OTP VERIFICATION
# --------------------------------------------------

@require_http_methods(['GET', 'POST'])
def verify_login_otp(request):

    user_id = request.session.get(
        'pending_otp_user_id'
    )

    backend = request.session.get(
        'pending_otp_backend'
    )

    phone = request.session.get(
        'pending_otp_phone'
    )

    # Check whether a login verification is pending
    if not user_id or not backend or not phone:

        messages.error(
            request,
            'Please log in again to request a new OTP.'
        )

        return redirect('login')

    if request.method == 'POST':

        otp = request.POST.get(
            'otp', ''
        ).strip()

        # Validate OTP format
        if not re.fullmatch(r'\d{6}', otp):

            messages.error(
                request,
                'Please enter a valid six-digit OTP.'
            )

            return redirect('verify_login_otp')

        attempts = request.session.get(
            'otp_attempts', 0
        )

        # Limit incorrect verification attempts
        if attempts >= 5:

            for key in [
                'pending_otp_user_id',
                'pending_otp_backend',
                'pending_otp_phone',
                'otp_attempts',
            ]:

                request.session.pop(key, None)

            messages.error(
                request,
                'Maximum OTP attempts reached. Please log in again.'
            )

            return redirect('login')

        try:

            # Verify OTP using MSG91
            verified = verify_login_otp(
                phone,
                otp
            )

        except Exception:

            messages.error(
                request,
                'OTP verification service is unavailable. '
                'Please try again.'
            )

            return redirect('verify_login_otp')

        if verified:

            try:

                student = Student.objects.get(
                    pk=user_id
                )

            except Student.DoesNotExist:

                messages.error(
                    request,
                    'Student account not found.'
                )

                return redirect('login')

            # Confirm that the registered number has not changed
            current_phone = (
                getattr(student, 'phone_number', '')
                or getattr(student, 'phone', '')
            )

            current_phone = re.sub(
                r'\D', '', str(current_phone)
            )

            if current_phone != phone:

                messages.error(
                    request,
                    'Registered mobile number changed. Please log in again.'
                )

                return redirect('login')

            # Complete Django authentication after OTP verification
            auth_login(
                request,
                student,
                backend=backend
            )

            # Record successful login activity
            LoginActivity.objects.create(
                student=student,
                session_key=request.session.session_key
            )

            # Clear temporary OTP session information
            for key in [
                'pending_otp_user_id',
                'pending_otp_backend',
                'pending_otp_phone',
                'otp_attempts',
            ]:

                request.session.pop(key, None)

            messages.success(
                request,
                'Login successful! Welcome to RIT Campus Notes Portal.'
            )

            return redirect('dashboard')

        else:

            request.session['otp_attempts'] = attempts + 1

            messages.error(
                request,
                'Incorrect or expired OTP. Please try again.'
            )

    return render(
        request,
        'accounts/verify_otp.html'
    )


# --------------------------------------------------
# STUDENT DASHBOARD
# --------------------------------------------------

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


# --------------------------------------------------
# STUDENT LOGOUT
# --------------------------------------------------

@login_required
def student_logout(request):

    activity = LoginActivity.objects.filter(
        student=request.user,
        logout_at__isnull=True
    ).order_by('-login_at').first()

    if activity:

        activity.logout_at = timezone.now()

        activity.save(
            update_fields=['logout_at']
        )

    auth_logout(request)

    return redirect('login')
