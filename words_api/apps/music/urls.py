from django.urls import path
from .views import RecommendView, RankingView, CategoriesView, SearchView, SongDetailView, PlayRecordView, AudioProxyView, NeteaseSearchView, NeteaseUrlView, NeteaseLyricView

urlpatterns = [
    path('recommend/', RecommendView.as_view(), name='recommend'),
    path('ranking/', RankingView.as_view(), name='ranking'),
    path('categories/', CategoriesView.as_view(), name='categories'),
    path('search/', SearchView.as_view(), name='search'),
    path('songs/<int:song_id>/', SongDetailView.as_view(), name='song-detail'),
    path('play/', PlayRecordView.as_view(), name='play-record'),
    path('audio/<int:song_id>/', AudioProxyView.as_view(), name='audio-proxy'),
    
    path('netease/search/', NeteaseSearchView.as_view(), name='netease-search'),
    path('netease/url/', NeteaseUrlView.as_view(), name='netease-url'),
    path('netease/lyric/', NeteaseLyricView.as_view(), name='netease-lyric'),
]
