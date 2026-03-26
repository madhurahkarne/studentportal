from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from accounts import views as accounts_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', accounts_views.home, name='home'),
    path('about/', accounts_views.about, name='about'),   # ही ओळ नसेल तर काढून टाका
    path('accounts/', include('accounts.urls')),
    path('company/', include('company.urls')),
    path('student/', include('student.urls')),
    path('jobs/', include('jobs.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)