
from django.contrib.auth.backends import BaseBackend
from .models import Student


class EmailOrUSNBackend(BaseBackend):

    def authenticate(self, request, username=None, password=None, **kwargs):

        # Get the login identifier
        identifier = username or kwargs.get('email')

        if not identifier or not password:
            return None

        identifier = identifier.strip()

        # Search student using email or USN
        student = Student.objects.filter(
            email__iexact=identifier
        ).first()

        if student is None:
            student = Student.objects.filter(
                usn__iexact=identifier
            ).first()

        # Verify password and account status
        if student is not None:
            if student.check_password(password) and student.is_active:
                return student

        return None

    def get_user(self, user_id):

        try:
            return Student.objects.get(pk=user_id, is_active=True)

        except Student.DoesNotExist:
            return None
