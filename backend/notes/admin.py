
from django.contrib import admin
from django.utils import timezone
from .models import Note, Subject


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):

    list_display = (
        'title',
        'subject',
        'get_subject_code',
        'semester',
        'uploaded_by',
        'status',
        'uploaded_at'
    )

    list_filter = (
        'status',
        'semester',
        'uploaded_at'
    )

    search_fields = (
        'title',
        'subject',
        'subject_catalog__name',
        'subject_catalog__code',
        'uploaded_by__email'
    )

    actions = ['approve_notes', 'reject_notes']

    @admin.display(description='Subject Code')
    def get_subject_code(self, obj):
        if obj.subject_catalog:
            return obj.subject_catalog.code
        return '-'

    @admin.action(description='Approve selected notes')
    def approve_notes(self, request, queryset):

        queryset.update(
            status='approved',
            reviewed_by=request.user,
            reviewed_at=timezone.now(),
            rejection_reason=''
        )

    @admin.action(description='Reject selected notes')
    def reject_notes(self, request, queryset):

        queryset.update(
            status='rejected',
            reviewed_by=request.user,
            reviewed_at=timezone.now()
        )


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):

    list_display = (
        'code',
        'name',
        'syllabus',
        'branch',
        'year',
        'semester',
        'subject_type',
        'cycle'
    )

    list_filter = (
        'syllabus',
        'branch',
        'year',
        'semester',
        'subject_type',
        'cycle'
    )

    search_fields = (
        'code',
        'name',
        'branch'
    )

    ordering = ('branch', 'semester', 'code')
