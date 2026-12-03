
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Student


@admin.register(Student)
class StudentAdmin(UserAdmin):

    model = Student

    list_display = (
        'email',
        'full_name',
        'usn',
        'semester',
        'branch',
        'is_staff',
    )

    ordering = ('email',)

    fieldsets = (
        ('Login Information', {
            'fields': ('email', 'password')
        }),
        ('Student Information', {
            'fields': (
                'full_name',
                'phone_number',
                'usn',
                'semester',
                'branch',
                'cycle',
            )
        }),
        ('Permissions', {
            'fields': (
                'is_active',
                'is_staff',
                'is_superuser',
                'groups',
                'user_permissions',
            )
        }),
        ('Important Dates', {
            'fields': ('last_login', 'date_joined')
        }),
    )

    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': (
                'email',
                'full_name',
                'phone_number',
                'semester',
                'branch',
                'cycle',
                'usn',
                'password1',
                'password2',
                'is_staff',
                'is_superuser',
            ),
        }),
    )

    search_fields = ('email', 'full_name', 'usn')
