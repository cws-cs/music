from rest_framework.views import APIView
from rest_framework.response import Response
from .models import SongFavorite
from .serializers import FavoriteSongSerializer, AddFavoriteSerializer
from apps.music.models import Song
from utils.response import success_response, error_response


def get_user(request):
    """已登录用真实用户，未登录用匿名公共用户"""
    if request.user.is_authenticated:
        return request.user
    from django.contrib.auth.models import User
    user, _ = User.objects.get_or_create(username='__anonymous__')
    return user


class FavoriteListView(APIView):
    permission_classes = []

    def get(self, request):
        user = get_user(request)
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 50))
        favorites = SongFavorite.objects.filter(user=user).order_by('-created_at')
        count = favorites.count()
        favorites = favorites[(page - 1) * page_size:page * page_size]
        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'results': FavoriteSongSerializer(favorites, many=True, context={'request': request}).data,
                'count': count,
                'page': page,
                'page_size': page_size,
            }
        })

    def post(self, request):
        user = get_user(request)
        song_id = request.data.get('song_id')
        source = request.data.get('source', '')
        title = request.data.get('title', '')
        artist_name = request.data.get('artist_name', '')
        cover_url = request.data.get('cover_url', '')
        duration = request.data.get('duration', 0)

        if not song_id:
            return Response(error_response('请提供歌曲ID'))

        # 在线歌曲
        if source in ('netease', 'kuwo', 'kugou', 'bilibili', 'migu', 'qq'):
            existing = SongFavorite.objects.filter(
                user=user,
                online_song_id=str(song_id),
                online_source=source
            ).first()
            if existing:
                return Response(error_response('已收藏', 409))

            SongFavorite.objects.create(
                user=user,
                online_song_id=str(song_id),
                online_title=title,
                online_artist=artist_name,
                online_cover=cover_url,
                online_duration=duration,
                online_source=source
            )
            return Response(success_response(message='收藏成功'))

        # 本地歌曲
        try:
            song = Song.objects.get(id=song_id, is_deleted=False)
            favorite, created = SongFavorite.objects.get_or_create(user=user, song=song)
            if created:
                return Response(success_response(message='收藏成功'))
            else:
                return Response(error_response('已收藏', 409))
        except Song.DoesNotExist:
            # 本地查不到且没传 source，兜底按在线歌曲写入
            existing = SongFavorite.objects.filter(
                user=user,
                online_song_id=str(song_id),
                online_source='netease'
            ).first()
            if existing:
                return Response(error_response('已收藏', 409))
            SongFavorite.objects.create(
                user=user,
                online_song_id=str(song_id),
                online_title=title,
                online_artist=artist_name,
                online_cover=cover_url,
                online_duration=duration,
                online_source='netease'
            )
            return Response(success_response(message='收藏成功'))


class FavoriteSongView(APIView):
    permission_classes = []

    def delete(self, request, song_id):
        user = get_user(request)
        source = request.query_params.get('source', '')

        # 在线歌曲取消收藏
        if source in ('netease', 'kuwo', 'kugou', 'bilibili', 'migu', 'qq'):
            try:
                favorite = SongFavorite.objects.get(
                    user=user,
                    online_song_id=str(song_id),
                    online_source=source
                )
                favorite.delete()
                return Response(success_response(message='取消收藏'))
            except SongFavorite.DoesNotExist:
                return Response(error_response('未收藏', 404))

        # 本地歌曲取消收藏
        try:
            song = Song.objects.get(id=song_id, is_deleted=False)
            favorite = SongFavorite.objects.get(user=user, song=song)
            favorite.delete()
            return Response(success_response(message='取消收藏'))
        except Song.DoesNotExist:
            # 本地查不到，尝试按在线歌曲删除
            try:
                favorite = SongFavorite.objects.get(
                    user=user,
                    online_song_id=str(song_id)
                )
                favorite.delete()
                return Response(success_response(message='取消收藏'))
            except SongFavorite.DoesNotExist:
                return Response(error_response('未收藏', 404))
        except SongFavorite.DoesNotExist:
            return Response(error_response('未收藏', 404))
