from django.urls import path
from .views import (
    OfficialPlaylistListView,
    OfficialPlaylistDetailView,
    UserPlaylistListView,
    UserPlaylistDetailView,
    UserPlaylistSongsView,
)

urlpatterns = [
    path('official/', OfficialPlaylistListView.as_view(), name='official-playlists'),
    path('official/<int:playlist_id>/', OfficialPlaylistDetailView.as_view(), name='official-playlist-detail'),
    path('user/', UserPlaylistListView.as_view(), name='user-playlists'),
    path('user/<int:playlist_id>/', UserPlaylistDetailView.as_view(), name='user-playlist-detail'),
    path('user/<int:playlist_id>/songs/', UserPlaylistSongsView.as_view(), name='user-playlist-songs'),
    path('user/<int:playlist_id>/songs/<int:song_id>/', UserPlaylistSongsView.as_view(), name='user-playlist-remove-song'),
]
