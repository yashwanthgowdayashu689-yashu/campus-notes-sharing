
from django.urls import path
from . import views

urlpatterns = [
    # STUDENT PAGES
    path('dashboard/', views.dashboard, name='dashboard'),
    path('explore/', views.explore_notes, name='explore_notes'),
    path('subject/<int:subject_id>/', views.subject_notes, name='subject_notes'),
    path('upload/', views.upload_note, name='upload_note'),
    path('list/', views.notes_list, name='notes_list'),
    path('my-notes/', views.my_notes, name='my_notes'),

    # CLOUDINARY DIRECT UPLOAD
    path(
        'cloudinary-signature/',
        views.cloudinary_upload_signature,
        name='cloudinary_upload_signature'
    ),

    # ADMIN PAGES
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-notes/', views.admin_notes, name='admin_notes'),
    path('admin-students/', views.admin_students, name='admin_students'),

    # ADMIN NOTE ACTIONS
    path('admin-notes/approve/<int:note_id>/', views.approve_note, name='approve_note'),
    path('admin-notes/reject/<int:note_id>/', views.reject_note, name='reject_note'),
    path('admin-notes/delete/<int:note_id>/', views.admin_delete_note, name='admin_delete_note'),
    path('admin-notes/view/<int:note_id>/', views.admin_view_note_file, name='admin_view_note_file'),

    # SUBJECT MODULES
    path('subject-modules/', views.get_subject_modules, name='get_subject_modules'),
]
