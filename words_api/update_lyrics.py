#!/usr/bin/env python3
import os
import sys
import requests
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Song
from opencc import OpenCC

cc = OpenCC('t2s')

LRCLIB_API = 'https://lrclib.net/api/search'

SONGS_TO_UPDATE = [
    {'title': '可惜没如果', 'artist': '林俊杰'},
    {'title': '青花瓷', 'artist': '周杰伦'},
    {'title': '花海', 'artist': '周杰伦'},
    {'title': '平凡的一天', 'artist': '毛不易'},
    {'title': '十年', 'artist': '陈奕迅'},
    {'title': '多远都要在一起', 'artist': '邓紫棋'},
    {'title': '明天过后', 'artist': '张杰'},
    {'title': '年少有为', 'artist': '李荣浩'},
]

def fetch_lyrics(track_name, artist_name):
    try:
        params = {
            'track_name': track_name,
            'artist_name': artist_name
        }
        resp = requests.get(LRCLIB_API, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        
        if not data:
            print(f"  未找到歌词: {track_name} - {artist_name}")
            return None
        
        lyrics = None
        for item in data:
            if 'syncedLyrics' in item and item['syncedLyrics']:
                lyrics = item['syncedLyrics']
                break
        
        if not lyrics and data[0].get('plainLyrics'):
            lyrics = data[0]['plainLyrics']
        
        if lyrics:
            lyrics = cc.convert(lyrics)
        
        return lyrics
    except Exception as e:
        print(f"  获取歌词失败: {e}")
        return None

def main():
    print("\n" + "="*60)
    print("使用LRCLIB API更新歌词")
    print("="*60)
    
    updated_count = 0
    for song_info in SONGS_TO_UPDATE:
        title = song_info['title']
        artist = song_info['artist']
        
        print(f"\n正在获取: {title} - {artist}")
        lyrics = fetch_lyrics(title, artist)
        
        if lyrics:
            try:
                song = Song.objects.get(title=title, artist__name=artist)
                song.lyrics = lyrics
                song.save()
                print(f"  ✓ 成功更新歌词")
                updated_count += 1
            except Song.DoesNotExist:
                print(f"  ✗ 歌曲不存在于数据库")
            except Exception as e:
                print(f"  ✗ 更新失败: {e}")
    
    print("\n" + "="*60)
    print(f"更新完成! 成功更新 {updated_count}/{len(SONGS_TO_UPDATE)} 首歌曲")
    print("="*60)

if __name__ == "__main__":
    main()
