
from django.contrib.auth.backends import BaseBackend
from .models import Student


class EmailOrUSNBackend(BaseBackend):

    def authenticate(self, request, username=None, password=None, **kwargs):

        identifier = username or kwargs.get("email")

        if not identifier or not password:
            return None

        # Check email first
        student = Student.objects.filter(
            email__iexact=identifier
        ).first()

        # If email is not found, check USN
        if student is None:
            student = Student.objects.filter(
                usn__iexact=identifier
            ).first()

        if student and student.check_password(password) and student.is_active:
            return student

        return None

    def get_user(self, user_id):
        try:
            return Student.objects.get(pk=user_id)
        except Student.DoesNotExist:
            return None
