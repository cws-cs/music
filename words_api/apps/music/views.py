from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.db.models import Q
from django.core.cache import cache
from .models import Song, Artist, Category
from .serializers import SongSerializer, SongDetailSerializer, CategorySerializer
from utils.response import success_response, error_response

NETEASE_API_BASE = "http://127.0.0.1:3000"
UNM_API_BASE = "http://127.0.0.1:4000"

class RecommendView(APIView):
    permission_classes = []

    def get(self, request):
        cache_key = 'music_recommend'
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(success_response(cached_data))

        hot_songs = Song.objects.filter(is_hot=True, is_deleted=False).select_related('artist')[:10]
        new_songs = Song.objects.filter(is_new=True, is_deleted=False).select_related('artist')[:10]
        categories = Category.objects.filter(is_deleted=False)[:8]

        data = {
            'hot_songs': SongSerializer(hot_songs, many=True, context={'request': request}).data,
            'new_songs': SongSerializer(new_songs, many=True, context={'request': request}).data,
            'categories': CategorySerializer(categories, many=True).data,
        }
        cache.set(cache_key, data, 300)
        return Response(success_response(data))

class RankingView(APIView):
    permission_classes = []

    def get(self, request):
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))

        cache_key = f'music_ranking_{page}_{page_size}'
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(success_response(cached_data))

        total = Song.objects.filter(is_deleted=False).count()
        offset = (page - 1) * page_size
        songs = Song.objects.filter(is_deleted=False).select_related('artist').order_by('-play_count')[offset:offset + page_size]
        
        ranking = []
        audio_base_url = f"{request.scheme}://{request.get_host()}/api/v1/music/audio/"
        for idx, song in enumerate(songs, offset + 1):
            ranking.append({
                'rank': idx,
                'song_id': song.id,
                'id': song.id,
                'title': song.title,
                'artist_name': song.artist.name,
                'cover_url': song.cover_url,
                'audio_url': f"{audio_base_url}{song.id}/",
                'play_count': song.play_count,
                'duration': song.duration,
            })
        
        data = {
            'ranking': ranking,
            'count': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size,
        }
        cache.set(cache_key, data, 300)
        return Response(success_response(data))

class CategoriesView(APIView):
    permission_classes = []

    def get(self, request):
        cache_key = 'music_categories'
        cached_data = cache.get(cache_key)
        if cached_data:
            return Response(success_response(cached_data))

        categories = Category.objects.filter(is_deleted=False)
        cache.set(cache_key, CategorySerializer(categories, many=True).data, 300)
        return Response(success_response(CategorySerializer(categories, many=True).data))

class SearchView(APIView):
    permission_classes = []

    def get(self, request):
        keyword = request.query_params.get('keyword', '')
        search_type = request.query_params.get('type', 'song')
        page = int(request.query_params.get('page', 1))
        page_size = int(request.query_params.get('page_size', 20))

        if not keyword:
            return Response(error_response('请输入搜索关键词'))

        results = []
        if search_type == 'song':
            songs = Song.objects.filter(
                Q(title__icontains=keyword) | Q(artist__name__icontains=keyword),
                is_deleted=False
            )[(page-1)*page_size:page*page_size]
            count = Song.objects.filter(
                Q(title__icontains=keyword) | Q(artist__name__icontains=keyword),
                is_deleted=False
            ).count()
            results = SongSerializer(songs, many=True).data
        elif search_type == 'artist':
            artists = Artist.objects.filter(name__icontains=keyword, is_deleted=False)[:page_size]
            results = [{'id': a.id, 'name': a.name, 'avatar': a.avatar} for a in artists]
            count = Artist.objects.filter(name__icontains=keyword, is_deleted=False).count()
        elif search_type == 'playlist':
            from apps.playlists.models import OfficialPlaylist
            playlists = OfficialPlaylist.objects.filter(
                Q(name__icontains=keyword) | Q(description__icontains=keyword),
                is_deleted=False
            )[:page_size]
            results = [{'id': p.id, 'name': p.name, 'cover_url': p.cover_url} for p in playlists]
            count = OfficialPlaylist.objects.filter(
                Q(name__icontains=keyword) | Q(description__icontains=keyword),
                is_deleted=False
            ).count()

        return Response({
            'code': 200,
            'message': 'success',
            'data': {
                'results': results,
                'count': count,
                'page': page,
                'page_size': page_size,
            }
        })

class SongDetailView(APIView):
    permission_classes = []

    def get(self, request, song_id):
        try:
            song = Song.objects.get(id=song_id, is_deleted=False)
            serializer = SongDetailSerializer(song, context={'request': request})
            return Response(success_response(serializer.data))
        except Song.DoesNotExist:
            return Response(error_response('歌曲不存在', 404))

class PlayRecordView(APIView):
    permission_classes = []

    def post(self, request):
        song_id = request.data.get('song_id')
        source = request.data.get('source', '')
        title = request.data.get('title', '')
        artist_name = request.data.get('artist_name', '')
        cover_url = request.data.get('cover_url', '')
        duration = request.data.get('duration', 0)

        from apps.history.models import PlayHistory

        # 已登录就用 user，未登录就用匿名公共用户
        if request.user.is_authenticated:
            user = request.user
        else:
            from django.contrib.auth.models import User
            user, _ = User.objects.get_or_create(username='__anonymous__')

        if source == 'netease':
            PlayHistory.objects.create(
                user=user,
                online_song_id=str(song_id),
                online_title=title,
                online_artist=artist_name,
                online_cover=cover_url,
                online_duration=duration,
                online_source='netease'
            )
        else:
            try:
                song = Song.objects.get(id=song_id, is_deleted=False)
                song.play_count += 1
                song.save()

                PlayHistory.objects.create(user=user, song=song)

                if request.user.is_authenticated:
                    profile = request.user.profile
                    profile.total_listen_count += 1
                    profile.save()
            except Song.DoesNotExist:
                # 在线歌曲没传 source 时也按 online 写入，避免漏记
                PlayHistory.objects.create(
                    user=user,
                    online_song_id=str(song_id),
                    online_title=title,
                    online_artist=artist_name,
                    online_cover=cover_url,
                    online_duration=duration,
                    online_source='netease'
                )

        return Response(success_response(message='记录成功'))


class AudioProxyView(APIView):
    permission_classes = []

    def get(self, request, song_id):
        import os
        import re
        from django.conf import settings
        from django.http import FileResponse, HttpResponse

        is_vip = False
        
        token = request.query_params.get('token', '')
        if token:
            from rest_framework_simplejwt.tokens import AccessToken
            try:
                access_token = AccessToken(token)
                user_id = access_token['user_id']
                from django.contrib.auth.models import User
                user = User.objects.get(id=user_id)
                is_vip = user.profile.has_vip()
            except Exception:
                pass
        
        if not is_vip and request.user and request.user.is_authenticated:
            try:
                is_vip = request.user.profile.has_vip()
            except Exception:
                pass

        try:
            song = Song.objects.get(id=song_id, is_deleted=False)
        except Song.DoesNotExist:
            return Response(error_response('歌曲不存在', 404))

        audio_dir = os.path.join(settings.STATIC_ROOT, 'audio')

        local_path = None
        content_type = 'audio/mpeg'
        
        ext_order = ['mp3', 'wav', 'm4a', 'ogg', 'flac']
        for ext in ext_order:
            candidate = os.path.join(audio_dir, f'song_{song_id}.{ext}')
            if os.path.exists(candidate):
                local_path = candidate
                break
        
        if local_path:
            with open(local_path, 'rb') as f:
                header = f.read(4)
            
            if header[:3] == b'ID3' or header[:2] == b'\xff\xf3' or header[:2] == b'\xff\xfb':
                content_type = 'audio/mpeg'
            elif header[:4] == b'fLaC':
                content_type = 'audio/flac'
            elif header[:4] == b'OggS':
                content_type = 'audio/ogg'
            elif header[:4] == b'RIFF':
                content_type = 'audio/wav'
            elif header[:4] == b'ftyp':
                content_type = 'audio/mp4'
            else:
                content_type = 'audio/mpeg'
            
            return self._serve_local(request, local_path, content_type, is_vip)

        if song.audio_url:
            return self._proxy_remote(request, song.audio_url, is_vip)

        return Response(error_response('音频文件不存在，请将 MP3 放入 static/audio/ 目录'), status=404)

    def _serve_local(self, request, file_path, content_type, is_vip=False):
        """本地文件流式返回，支持 Range 断点续传（拖动进度条）"""
        import os
        import re
        from django.http import FileResponse, HttpResponse

        file_size = os.path.getsize(file_path)
        
        max_duration_bytes = 30 * 128 * 1024
        actual_end = file_size - 1
        if not is_vip and file_size > max_duration_bytes:
            actual_end = max_duration_bytes

        range_header = request.META.get('HTTP_RANGE', '').strip()

        if range_header:
            match = re.match(r'bytes=(\d+)-(\d*)', range_header)
            if match:
                start = int(match.group(1))
                end = int(match.group(2)) if match.group(2) else actual_end
                end = min(end, actual_end)
                if start >= file_size:
                    resp = HttpResponse(status=416)
                    resp['Content-Range'] = f'bytes */{file_size}'
                    return resp
                length = end - start + 1
                f = open(file_path, 'rb')
                f.seek(start)
                resp = HttpResponse(f.read(length), content_type=content_type, status=206)
                resp['Content-Length'] = length
                resp['Content-Range'] = f'bytes {start}-{end}/{file_size}'
                resp['Accept-Ranges'] = 'bytes'
                return resp

        f = open(file_path, 'rb')
        if not is_vip and file_size > max_duration_bytes:
            content = f.read(max_duration_bytes)
            resp = HttpResponse(content, content_type=content_type)
            resp['Content-Length'] = max_duration_bytes
            resp['Accept-Ranges'] = 'bytes'
        else:
            resp = FileResponse(f, content_type=content_type)
            resp['Content-Length'] = file_size
            resp['Accept-Ranges'] = 'bytes'
        return resp

    def _proxy_remote(self, request, url, is_vip=False):
        """转发远程音频，支持 Range 断点续传"""
        import requests
        from django.http import HttpResponse

        max_duration_bytes = 30 * 128 * 1024

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            range_header = request.META.get('HTTP_RANGE', '').strip()
            
            if range_header:
                headers['Range'] = range_header
                resp = requests.get(url, headers=headers, timeout=15)
                content_type = resp.headers.get('Content-Type', 'audio/mpeg')
                content_length = resp.headers.get('Content-Length', str(len(resp.content)))
                content_range = resp.headers.get('Content-Range')
                
                if not is_vip:
                    content = resp.content[:max_duration_bytes]
                    content_length = str(len(content))
                
                response = HttpResponse(content if not is_vip else resp.content, content_type=content_type, status=206)
                response['Content-Length'] = content_length
                if content_range:
                    response['Content-Range'] = content_range
                response['Accept-Ranges'] = 'bytes'
            else:
                resp = requests.get(url, headers=headers, timeout=15)
                content_type = resp.headers.get('Content-Type', 'audio/mpeg')
                
                if not is_vip:
                    content = resp.content[:max_duration_bytes]
                    content_length = str(len(content))
                else:
                    content_length = str(len(resp.content))
                
                response = HttpResponse(content if not is_vip else resp.content, content_type=content_type, status=200)
                response['Content-Length'] = content_length
                response['Accept-Ranges'] = 'bytes'
            
            response['Access-Control-Allow-Origin'] = '*'
            response['Access-Control-Allow-Methods'] = 'GET, HEAD, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Range'
            
            return response
        except Exception as e:
            return Response(error_response(f'远程音频获取失败: {e}'), status=502)


class NeteaseSearchView(APIView):
    permission_classes = []

    def get(self, request):
        keywords = request.query_params.get('keywords', '')
        limit = int(request.query_params.get('limit', 20))

        if not keywords:
            return Response(error_response('请输入搜索关键词'))

        try:
            import requests

            resp = requests.get(
                f"{NETEASE_API_BASE}/cloudsearch",
                params={
                    'keywords': keywords,
                    'type': 1,
                    'offset': 0,
                    'limit': limit
                },
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Referer': 'https://music.163.com/'
                },
                timeout=10
            )

            resp.encoding = 'utf-8'
            data = resp.json()

            if data.get('code') == 200:
                songs = []
                for song in data.get('result', {}).get('songs', []):
                    album = song.get('al') or {}
                    artists = song.get('ar') or []
                    songs.append({
                        'id': song.get('id'),
                        'title': song.get('name'),
                        'artist_name': artists[0].get('name', '') if artists else '',
                        'cover_url': album.get('picUrl', ''),
                        'duration': (song.get('dt', 0) or 0) // 1000,
                        'source': 'netease'
                    })
                return Response(success_response({'songs': songs, 'count': len(songs)}))
            else:
                return Response(error_response('搜索失败'))
        except Exception as e:
            return Response(error_response(f'搜索失败: {e}'), status=502)


class NeteaseUrlView(APIView):
    permission_classes = []

    def get(self, request):
        song_id = request.query_params.get('id', '')
        
        if not song_id:
            return Response(error_response('请提供歌曲ID'))

        try:
            import requests
            
            resp = requests.get(
                f"{NETEASE_API_BASE}/song/enhance/player/url",
                params={
                    'ids': f"[{song_id}]",
                    'br': 320000
                },
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Referer': 'https://music.163.com/'
                },
                timeout=10
            )
            resp.encoding = 'utf-8'
            data = resp.json()
            
            if data.get('code') == 200:
                url_info = data.get('data', [])
                if url_info and url_info[0].get('url'):
                    return Response(success_response({'url': url_info[0]['url'], 'id': song_id}))
                
                try:
                    unm_resp = requests.get(
                        f"{UNM_API_BASE}/match",
                        params={'id': song_id},
                        timeout=8
                    )
                    unm_data = unm_resp.json()
                    play_url = unm_data.get('url')
                    if play_url:
                        return Response(success_response({'url': play_url, 'id': song_id}))
                except Exception:
                    pass
                
                return Response(error_response('暂无可用音源'))
            else:
                return Response(error_response('获取播放链接失败'))
        except Exception as e:
            return Response(error_response(f'获取播放链接失败: {e}'), status=502)


class NeteaseLyricView(APIView):
    permission_classes = []

    def get(self, request):
        song_id = request.query_params.get('id', '')
        
        if not song_id:
            return Response(error_response('请提供歌曲ID'))

        try:
            import requests
            
            resp = requests.get(
                f"{NETEASE_API_BASE}/song/lyric",
                params={
                    'id': song_id,
                    'lv': -1,
                    'kv': -1,
                    'tv': -1
                },
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                    'Referer': 'https://music.163.com/'
                },
                timeout=10
            )
            resp.encoding = 'utf-8'
            data = resp.json()
            
            if data.get('code') == 200:
                lyric = data.get('lrc', {}).get('lyric', '')
                return Response(success_response({'lyric': lyric}))
            else:
                return Response(error_response('获取歌词失败'))
        except Exception as e:
            return Response(error_response(f'获取歌词失败: {e}'), status=502)
