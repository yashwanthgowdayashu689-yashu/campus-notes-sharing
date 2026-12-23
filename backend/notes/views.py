
import time
import uuid
from datetime import timedelta
from functools import wraps

import cloudinary
import cloudinary.api
from cloudinary.utils import api_sign_request
from cloudinary.exceptions import Error as CloudinaryError

from django.conf import settings
from django.utils import timezone
from django.http import (
    HttpResponseNotFound,
    JsonResponse,
    HttpResponseForbidden,
)
from django.views.decorators.http import require_GET, require_POST
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.db.models import Q

from accounts.models import Student, LoginActivity

from .forms import NoteUploadForm
from .models import Note, Subject, Module


BRANCHES = [
    ('Computer Science and Engineering', 'Computer Science and Engineering'),
    ('Artificial Intelligence and Machine Learning', 'Artificial Intelligence and Machine Learning'),
    ('Artificial Intelligence and Data Science', 'Artificial Intelligence and Data Science'),
    ('Information Science and Engineering', 'Information Science and Engineering'),
    ('Electronics and Communication Engineering', 'Electronics and Communication Engineering'),
    ('Electrical and Electronics Engineering', 'Electrical and Electronics Engineering'),
    ('Mechanical Engineering', 'Mechanical Engineering'),
    ('Civil Engineering', 'Civil Engineering'),
    ('VLSI Design and Technology', 'VLSI Design and Technology'),
]


BRANCH_NAMES = {
    'CSE': 'Computer Science and Engineering',
    'AIM': 'Artificial Intelligence and Machine Learning',
    'AIML': 'Artificial Intelligence and Machine Learning',
    'AIDS': 'Artificial Intelligence and Data Science',
    'ISE': 'Information Science and Engineering',
    'ECE': 'Electronics and Communication Engineering',
    'EEE': 'Electrical and Electronics Engineering',
    'MECH': 'Mechanical Engineering',
    'CIVIL': 'Civil Engineering',
    'VLSI': 'VLSI Design and Technology',
}


# =====================================================
# CLOUDINARY CONFIGURATION
# =====================================================

def configure_cloudinary():
    config = settings.CLOUDINARY_STORAGE

    cloudinary.config(
        cloud_name=config.get('CLOUD_NAME'),
        api_key=config.get('API_KEY'),
        api_secret=config.get('API_SECRET'),
        secure=True,
    )


# =====================================================
# GENERATE SECURE DIRECT-UPLOAD SIGNATURE
# =====================================================

@login_required
@require_POST
def cloudinary_upload_signature(request):

    config = settings.CLOUDINARY_STORAGE

    if not all([
        config.get('CLOUD_NAME'),
        config.get('API_KEY'),
        config.get('API_SECRET'),
    ]):
        return JsonResponse(
            {'error': 'Cloudinary is not configured.'},
            status=503
        )

    configure_cloudinary()

    timestamp = int(time.time())

    # Separate folder for every logged-in student.
    public_id = (
        f"notes/{request.user.pk}/{uuid.uuid4().hex}.pdf"
    )

    params_to_sign = {
        'timestamp': timestamp,
        'public_id': public_id,
    }

    signature = api_sign_request(
        params_to_sign,
        config['API_SECRET']
    )

    return JsonResponse({
        'signature': signature,
        'timestamp': timestamp,
        'public_id': public_id,
        'api_key': config['API_KEY'],
        'cloud_name': config['CLOUD_NAME'],
    })


# =====================================================
# STUDENT DASHBOARD
# =====================================================

@login_required
def dashboard(request):
    return render(request, 'accounts/dashboard.html')


# =====================================================
# EXPLORE NOTES
# =====================================================

@login_required
def explore_notes(request):

    syllabus = request.GET.get('syllabus', 'VTU')
    branch = request.GET.get('branch', '')
    semester = request.GET.get('semester', '')

    subjects = Subject.objects.none()

    if branch and semester:
        subjects = Subject.objects.filter(
            syllabus=syllabus,
            branch=branch,
            semester=semester
        ).order_by('code', 'name')

    return render(request, 'notes/explore.html', {
        'syllabus': syllabus,
        'branch': branch,
        'semester': semester,
        'branches': BRANCHES,
        'semesters': range(1, 9),
        'subjects': subjects,
    })


# =====================================================
# SUBJECT NOTES
# =====================================================

@login_required
def subject_notes(request, subject_id):

    subject = get_object_or_404(Subject, id=subject_id)

    modules = Module.objects.filter(
        subject=subject
    ).order_by('number')

    unassigned_notes = Note.objects.filter(
        subject_catalog=subject,
        module__isnull=True,
        status='approved'
    ).order_by('-uploaded_at')

    return render(request, 'notes/subject_notes.html', {
        'subject': subject,
        'modules': modules,
        'unassigned_notes': unassigned_notes,
    })


# =====================================================
# GET SUBJECT MODULES
# =====================================================

@login_required
def get_subject_modules(request):

    subject_id = request.GET.get('subject_id')

    modules = Module.objects.filter(
        subject_id=subject_id
    ).order_by('number')

    data = [
        {
            'id': module.id,
            'name': module.title or f'Module {module.number}'
        }
        for module in modules
    ]

    return JsonResponse(data, safe=False)


# =====================================================
# UPLOAD NOTES
# =====================================================

@login_required
def upload_note(request):

    branch_code = getattr(request.user, 'branch', '')
    student_branch = BRANCH_NAMES.get(branch_code, branch_code)
    student_cycle = getattr(request.user, 'cycle', '').strip().title()

    initial_data = {
        'branch': student_branch,
        'semester': str(request.user.semester),
    }

    if request.method == 'POST':

        form = NoteUploadForm(request.POST)

        if form.is_valid():

            public_id = request.POST.get(
                'cloudinary_public_id', ''
            ).strip()

            # Only accept this student's own Cloudinary folder.
            expected_prefix = f"notes/{request.user.pk}/"

            if not public_id.startswith(expected_prefix):
                form.add_error(
                    None,
                    'Invalid upload. Please upload your PDF again.'
                )

            else:
                try:
                    configure_cloudinary()

                    resource = cloudinary.api.resource(
                        public_id,
                        resource_type='raw',
                        type='upload'
                    )

                    file_size = int(resource.get('bytes', 0))
                    file_format = (
                        resource.get('format') or ''
                    ).lower()
                    resource_type = resource.get('resource_type', '')

                    # Cloudinary raw uploads may return an empty
                    # format. Use the generated .pdf public ID
                    # extension as a fallback.
                    is_pdf = (
                        file_format == 'pdf'
                        or public_id.lower().endswith('.pdf')
                    )

                    if resource_type != 'raw':
                        form.add_error(
                            None,
                            'Invalid uploaded file.'
                        )

                    elif file_size <= 0 or file_size > 10 * 1024 * 1024:
                        form.add_error(
                            None,
                            'The uploaded PDF must not exceed 10 MB.'
                        )

                    elif not is_pdf:
                        form.add_error(
                            None,
                            'Only PDF files are allowed.'
                        )

                    else:
                        data = form.cleaned_data
                        selected_subject = data['subject_catalog']

                        note = Note(
                            title=data['title'],
                            subject=selected_subject.name,
                            subject_catalog=selected_subject,
                            module=data['module'],
                            semester=data['semester'],
                            description=data['description'],
                            uploaded_by=request.user,
                        )

                        # Save Cloudinary public ID, not PDF bytes.
                        note.file = public_id
                        note.save()

                        return redirect('my_notes')

                except CloudinaryError:
                    form.add_error(
                        None,
                        'Could not verify the uploaded PDF. Please try again.'
                    )

    else:

        form = NoteUploadForm(initial=initial_data)

        branch = request.GET.get('branch')
        semester = request.GET.get('semester')

        if branch and semester:
            form = NoteUploadForm(initial={
                'branch': branch,
                'semester': semester,
            })

    return render(request, 'notes/upload.html', {
        'form': form,
        'branches': BRANCHES,
        'semesters': range(1, 9),
        'branch': request.GET.get('branch', ''),
        'semester': request.GET.get('semester', ''),
        'cycle': student_cycle,
    })


# =====================================================
# ALL APPROVED NOTES
# =====================================================

@login_required
def notes_list(request):

    notes = Note.objects.filter(
        status='approved'
    ).order_by('-uploaded_at')

    search = request.GET.get('search', '')
    semester = request.GET.get('semester', '')

    if search:
        notes = notes.filter(
            Q(title__icontains=search) |
            Q(subject__icontains=search)
        )

    if semester:
        notes = notes.filter(semester=semester)

    return render(request, 'notes/notes_list.html', {
        'notes': notes,
        'search': search,
        'semester': semester,
    })


# =====================================================
# MY UPLOADED NOTES
# =====================================================

@login_required
def my_notes(request):

    notes = Note.objects.filter(
        uploaded_by=request.user
    ).order_by('-uploaded_at')

    return render(request, 'notes/my_notes.html', {
        'notes': notes,
    })


# =====================================================
# ADMIN ACCESS CONTROL
# =====================================================

def staff_required(view_func):

    @wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):

        if not request.user.is_staff:
            return HttpResponseForbidden("Admin access only.")

        return view_func(request, *args, **kwargs)

    return wrapper


# =====================================================
# ADMIN DASHBOARD
# =====================================================

@staff_required
def admin_dashboard(request):

    five_minutes_ago = timezone.now() - timedelta(minutes=5)

    online_students = LoginActivity.objects.filter(
        logout_at__isnull=True,
        last_activity_at__gte=five_minutes_ago
    ).values('student_id').distinct().count()

    context = {
        'total_students': Student.objects.filter(is_staff=False).count(),
        'total_notes': Note.objects.count(),
        'pending_notes': Note.objects.filter(status='pending').count(),
        'approved_notes': Note.objects.filter(status='approved').count(),
        'rejected_notes': Note.objects.filter(status='rejected').count(),
        'total_logins': LoginActivity.objects.count(),
        'total_logouts': LoginActivity.objects.filter(
            logout_at__isnull=False
        ).count(),
        'online_students': online_students,
        'recent_notes': Note.objects.select_related(
            'uploaded_by', 'subject_catalog'
        ).order_by('-uploaded_at')[:5],
    }

    return render(
        request,
        'notes/admin/dashboard.html',
        context
    )


# =====================================================
# ADMIN NOTE MANAGEMENT
# =====================================================

@staff_required
def admin_notes(request):

    status = request.GET.get('status', 'pending')

    if status not in ['pending', 'approved', 'rejected', 'all']:
        status = 'pending'

    notes = Note.objects.select_related(
        'uploaded_by', 'subject_catalog'
    ).order_by('-uploaded_at')

    if status != 'all':
        notes = notes.filter(status=status)

    return render(request, 'notes/admin/notes.html', {
        'notes': notes,
        'selected_status': status,
    })


# =====================================================
# APPROVE NOTE
# =====================================================

@staff_required
@require_POST
def approve_note(request, note_id):

    note = get_object_or_404(Note, id=note_id)

    note.status = 'approved'
    note.reviewed_by = request.user
    note.reviewed_at = timezone.now()
    note.rejection_reason = ''
    note.save()

    return redirect('admin_notes')


# =====================================================
# REJECT NOTE
# =====================================================

@staff_required
@require_POST
def reject_note(request, note_id):

    note = get_object_or_404(Note, id=note_id)

    note.status = 'rejected'
    note.reviewed_by = request.user
    note.reviewed_at = timezone.now()
    note.rejection_reason = request.POST.get(
        'rejection_reason',
        'Rejected by administrator.'
    )
    note.save()

    return redirect('admin_notes')


# =====================================================
# ADMIN STUDENT MANAGEMENT
# =====================================================

@staff_required
def admin_students(request):

    students = Student.objects.filter(
        is_staff=False
    ).order_by('-date_joined')

    return render(request, 'notes/admin/students.html', {
        'students': students,
    })


# =====================================================
# DELETE NOTE
# =====================================================

@staff_required
@require_POST
def admin_delete_note(request, note_id):

    note = get_object_or_404(Note, id=note_id)

    if note.file:
        note.file.delete(save=False)

    note.delete()

    return redirect('admin_notes')


# =====================================================
# ADMIN VIEW UPLOADED FILE
# =====================================================

# =====================================================
# ADMIN VIEW UPLOADED FILE
# =====================================================

# =====================================================
# ADMIN VIEW UPLOADED FILE
# =====================================================

@staff_required
@require_GET
def admin_view_note_file(request, note_id):

    note = get_object_or_404(Note, id=note_id)

    if not note.file:
        return HttpResponseNotFound("Uploaded file not found.")

    try:
        public_id = note.file.name.lstrip('/')

        result = cloudinary.api.resource(
            public_id,
            resource_type='raw',
            type='upload'
        )

        file_url = result.get('secure_url')

        if not file_url:
            return HttpResponseNotFound(
                "Cloudinary file URL not available."
            )

        return redirect(file_url)

    except Exception as e:
        return HttpResponseNotFound(
            f"Unable to access uploaded PDF: {str(e)}"
        )