from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.core.cache import cache
from .models import OfficialPlaylist, UserPlaylist
from .serializers import (
    OfficialPlaylistSerializer,
    OfficialPlaylistDetailSerializer,
    UserPlaylistSerializer,
    UserPlaylistDetailSerializer,
    CreateUserPlaylistSerializer,
)
from apps.music.models import Song
from utils.response import success_response, error_response

class OfficialPlaylistListView(APIView):
    permission_classes = []

    def get(self, request):
        cache_key = 'official_playlists'
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(success_response(cached_data))

        playlists = OfficialPlaylist.objects.filter(is_deleted=False).order_by('sort_order')
        data = {
            'results': OfficialPlaylistSerializer(playlists, many=True).data,
            'count': playlists.count(),
            'page': 1,
            'page_size': playlists.count(),
        }
        cache.set(cache_key, data, 300)
        return Response(success_response(data))

class OfficialPlaylistDetailView(APIView):
    permission_classes = []

    def get(self, request, playlist_id):
        try:
            playlist = OfficialPlaylist.objects.get(id=playlist_id, is_deleted=False)
            serializer = OfficialPlaylistDetailSerializer(playlist)
            return Response(success_response(serializer.data))
        except OfficialPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))

class UserPlaylistListView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        playlists = UserPlaylist.objects.filter(user=request.user, is_deleted=False)
        return Response(success_response(UserPlaylistSerializer(playlists, many=True).data))

    def post(self, request):
        serializer = CreateUserPlaylistSerializer(data=request.data, context={'request': request})
        if serializer.is_valid():
            playlist = serializer.save()
            return Response(success_response(UserPlaylistSerializer(playlist).data, '创建成功'))
        return Response(error_response(serializer.errors))

class UserPlaylistDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, playlist_id):
        try:
            playlist = UserPlaylist.objects.get(id=playlist_id, user=request.user, is_deleted=False)
            serializer = UserPlaylistDetailSerializer(playlist)
            return Response(success_response(serializer.data))
        except UserPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))

    def put(self, request, playlist_id):
        try:
            playlist = UserPlaylist.objects.get(id=playlist_id, user=request.user, is_deleted=False)
            name = request.data.get('name')
            description = request.data.get('description')
            if name:
                playlist.name = name
            if description is not None:
                playlist.description = description
            playlist.save()
            return Response(success_response(message='更新成功'))
        except UserPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))

    def delete(self, request, playlist_id):
        try:
            playlist = UserPlaylist.objects.get(id=playlist_id, user=request.user, is_deleted=False)
            playlist.is_deleted = True
            playlist.save()
            return Response(success_response(message='删除成功'))
        except UserPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))

class UserPlaylistSongsView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, playlist_id):
        song_id = request.data.get('song_id')
        try:
            playlist = UserPlaylist.objects.get(id=playlist_id, user=request.user, is_deleted=False)
            song = Song.objects.get(id=song_id, is_deleted=False)
            playlist.songs.add(song)
            return Response(success_response(message='添加成功'))
        except UserPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))
        except Song.DoesNotExist:
            return Response(error_response('歌曲不存在', 404))

    def delete(self, request, playlist_id, song_id):
        try:
            playlist = UserPlaylist.objects.get(id=playlist_id, user=request.user, is_deleted=False)
            song = Song.objects.get(id=song_id, is_deleted=False)
            playlist.songs.remove(song)
            return Response(success_response(message='移除成功'))
        except UserPlaylist.DoesNotExist:
            return Response(error_response('歌单不存在', 404))
        except Song.DoesNotExist:
            return Response(error_response('歌曲不存在', 404))
