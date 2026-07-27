from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/v1/users/', include('apps.users.urls')),
    path('api/v1/music/', include('apps.music.urls')),
    path('api/v1/playlists/', include('apps.playlists.urls')),
    path('api/v1/favorites/', include('apps.favorites.urls')),
    path('api/v1/history/', include('apps.history.urls')),
    path('api/v1/upload/', include('apps.upload.urls')),
    path('api/v1/netease/', include('apps.netease.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
