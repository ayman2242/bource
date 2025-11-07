from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from .views import MultiStepFormView, thank_you, home, check_result ,check_status

app_name = 'applications'  # App namespace

urlpatterns = [
    path('', home, name='home'),
    path('apply/', MultiStepFormView.as_view(), name='application_form'),
    path('thank-you/<str:student_id>/<str:registration_code>/', 
        thank_you, name='thank_you'),
    path('check-status/', check_status, name='check_status'),
    path('check-result/', check_result, name='check_result'),
]

# Serve media files in development only
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)