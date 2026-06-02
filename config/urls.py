from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as acc_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', acc_views.home_view, name='home'),
    path('accounts/', include('accounts.urls')),
    path('', include('appointments.urls')),
    path('dashboard/', acc_views.dashboard_view, name='dashboard'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
