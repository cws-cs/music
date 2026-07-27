from django.urls import path
from .views import FavoriteListView, FavoriteSongView

urlpatterns = [
    path('songs/', FavoriteListView.as_view(), name='favorite-songs'),
    path('songs/<int:song_id>/', FavoriteSongView.as_view(), name='favorite-song-detail'),
]
