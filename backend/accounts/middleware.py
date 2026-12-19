
from django.utils import timezone
from .models import LoginActivity


class StudentActivityMiddleware:

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):

        if request.user.is_authenticated:

            LoginActivity.objects.filter(
                student=request.user,
                logout_at__isnull=True,
                session_key=request.session.session_key
            ).update(
                last_activity_at=timezone.now()
            )

        response = self.get_response(request)

        return response

