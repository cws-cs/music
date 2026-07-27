import requests
import os
import re
from rest_framework.views import APIView
from rest_framework.response import Response
from django.http import HttpResponse

from utils.response import success_response, error_response

# NeteaseCloudMusicApi 服务地址（搜索/歌词/免费直链）
NETEASE_API = 'http://127.0.0.1:3000'
# UnblockNeteaseMusic match shim（VIP/灰歌跨平台解锁）
UNM_SHIM = 'http://127.0.0.1:4000'
TIMEOUT = 12


class SearchView(APIView):
    """搜索网易云歌曲"""
    permission_classes = []

    def get(self, request):
        keywords = request.query_params.get('keywords', '').strip()
        if not keywords:
            return Response(error_response('keywords 不能为空', 400))
        limit = int(request.query_params.get('limit', 30))
        try:
            resp = requests.get(
                f'{NETEASE_API}/cloudsearch',
                params={'keywords': keywords, 'limit': limit},
                timeout=TIMEOUT,
            )
            data = resp.json()
        except Exception as e:
            return Response(error_response(f'网易云服务异常: {e}', 502))

        songs = (data.get('result') or {}).get('songs', [])
        results = []
        for s in songs:
            artists = s.get('ar') or []
            album = s.get('al') or {}
            results.append({
                'id': s.get('id'),
                'name': s.get('name'),
                'artist_name': artists[0].get('name') if artists else '',
                'artists': '/'.join(a.get('name', '') for a in artists),
                'album': album.get('name', ''),
                'album_id': album.get('id'),
                'cover_url': album.get('picUrl', ''),
                'duration': (s.get('dt') or 0) // 1000,
            })
        return Response(success_response({'results': results, 'count': len(results)}))


class SongUrlView(APIView):
    """获取播放直链：网易云原生接口 + UNM 跨平台解锁（VIP/灰歌）"""
    permission_classes = []

    def get(self, request):
        song_id = request.query_params.get('id', '').strip()
        if not song_id:
            return Response(error_response('id 不能为空', 400))

        url = None
        br = None
        size = None
        source = None

        # 第一步：网易云原生接口（免费歌曲直接返回直链）
        try:
            resp = requests.get(
                f'{NETEASE_API}/song/url',
                params={'id': song_id},
                timeout=TIMEOUT,
            )
            rows = (resp.json().get('data') or [])
            row = rows[0] if rows else {}
            url = row.get('url')
            br = row.get('br')
            size = row.get('size')
            if url:
                source = 'netease'
        except Exception:
            pass

        # 第二步：原生无链接（VIP/灰歌）→ UNM match 跨平台解锁
        if not url:
            try:
                unm_resp = requests.get(
                    f'{UNM_SHIM}/match',
                    params={'id': song_id},
                    timeout=15,
                )
                unm = unm_resp.json()
                if unm.get('code') == 200 and unm.get('url'):
                    url = unm['url']
                    br = unm.get('br') or br
                    size = unm.get('size') or size
                    source = unm.get('source') or 'unm'
            except Exception:
                pass

        return Response(success_response({
            'id': song_id,
            'url': url,
            'br': br,
            'size': size,
            'source': source,
            'message': None if url else '暂无可用音源',
        }))


class LyricView(APIView):
    """获取歌词（歌词不受 VIP 限制，始终走网易云）"""
    permission_classes = []

    def get(self, request):
        song_id = request.query_params.get('id', '').strip()
        if not song_id:
            return Response(error_response('id 不能为空', 400))
        try:
            resp = requests.get(
                f'{NETEASE_API}/lyric',
                params={'id': song_id},
                timeout=TIMEOUT,
            )
            data = resp.json()
        except Exception as e:
            return Response(error_response(f'网易云服务异常: {e}', 502))

        return Response(success_response({
            'id': song_id,
            'lyric': (data.get('lrc') or {}).get('lyric', ''),
            'tlyric': (data.get('tlyric') or {}).get('lyric', ''),
            'romalrc': (data.get('romalrc') or {}).get('lyric', ''),
        }))


class SongDetailView(APIView):
    """获取单曲详情"""
    permission_classes = []

    def get(self, request):
        song_id = request.query_params.get('id', '').strip()
        if not song_id:
            return Response(error_response('id 不能为空', 400))
        try:
            resp = requests.get(
                f'{NETEASE_API}/song/detail',
                params={'ids': song_id},
                timeout=TIMEOUT,
            )
            data = resp.json()
        except Exception as e:
            return Response(error_response(f'网易云服务异常: {e}', 502))

        songs = data.get('songs', [])
        if not songs:
            return Response(success_response(None))
        s = songs[0]
        artists = s.get('ar') or []
        album = s.get('al') or {}
        return Response(success_response({
            'id': s.get('id'),
            'name': s.get('name'),
            'artist_name': artists[0].get('name') if artists else '',
            'artists': '/'.join(a.get('name', '') for a in artists),
            'album': album.get('name', ''),
            'cover_url': album.get('picUrl', ''),
            'duration': (s.get('dt') or 0) // 1000,
        }))


class AudioProxyView(APIView):
    """代理网易云在线音频，非VIP用户限制30秒播放"""
    permission_classes = []

    def get(self, request):
        url = request.query_params.get('url', '')
        if not url:
            return Response(error_response('请提供音频URL', 400))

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

        max_duration_bytes = 30 * 128 * 1024

        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }
            range_header = request.META.get('HTTP_RANGE', '').strip()
            
            if range_header:
                headers['Range'] = range_header
                resp = requests.get(url, headers=headers, stream=True, timeout=60)
                content_type = resp.headers.get('Content-Type', 'audio/mpeg')
                content_length = resp.headers.get('Content-Length', str(len(resp.content)))
                content_range = resp.headers.get('Content-Range')
                
                content = b''
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:
                        content += chunk
                
                if not is_vip:
                    content = content[:max_duration_bytes]
                    content_length = str(len(content))
                
                response = HttpResponse(content, content_type=content_type, status=206)
                response['Content-Length'] = content_length
                if content_range:
                    response['Content-Range'] = content_range
                response['Accept-Ranges'] = 'bytes'
            else:
                resp = requests.get(url, headers=headers, stream=True, timeout=60)
                content_type = resp.headers.get('Content-Type', 'audio/mpeg')
                content_length = resp.headers.get('Content-Length', str(len(resp.content)))
                
                if is_vip:
                    content = b''
                    for chunk in resp.iter_content(chunk_size=8192):
                        if chunk:
                            content += chunk
                    
                    response = HttpResponse(content, content_type=content_type, status=200)
                    response['Content-Length'] = str(len(content))
                    response['Accept-Ranges'] = 'bytes'
                else:
                    content = b''
                    received = 0
                    for chunk in resp.iter_content(chunk_size=8192):
                        if received >= max_duration_bytes:
                            break
                        remaining = max_duration_bytes - received
                        content += chunk[:remaining]
                        received += len(chunk)
                    
                    response = HttpResponse(content, content_type=content_type, status=200)
                    response['Content-Length'] = str(len(content))
                    response['Accept-Ranges'] = 'bytes'
            
            response['Access-Control-Allow-Origin'] = '*'
            response['Access-Control-Allow-Methods'] = 'GET, HEAD, OPTIONS'
            response['Access-Control-Allow-Headers'] = 'Range'
            
            return response
        except Exception as e:
            return Response(error_response(f'远程音频获取失败: {e}'), status=502)
