
from django.contrib import admin
from django.urls import path, include
from django.shortcuts import redirect, render
from django.conf import settings
from django.conf.urls.static import static


def homepage(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    return render(request, 'accounts/home.html')


urlpatterns = [
    path('admin/', admin.site.urls),

    path(
        'admin-dashboard/',
        lambda request: redirect('admin:index')
    ),

    path('accounts/', include('accounts.urls')),
    path('notes/', include('notes.urls')),

    path('', homepage, name='home'),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
