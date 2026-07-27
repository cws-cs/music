from django.urls import path

from .views import SearchView, SongUrlView, LyricView, SongDetailView, AudioProxyView

urlpatterns = [
    path('search/', SearchView.as_view()),
    path('url/', SongUrlView.as_view()),
    path('lyric/', LyricView.as_view()),
    path('detail/', SongDetailView.as_view()),
    path('audio/', AudioProxyView.as_view()),
]
