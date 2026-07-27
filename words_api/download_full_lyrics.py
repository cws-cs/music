#!/usr/bin/env python3
import os
import sys
import django
import requests
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Song

def fetch_lyrics_from_meting(title, artist):
    try:
        search_url = f"https://api.i-meto.com/meting/api?server=netease&type=search&keyword={title} {artist}"
        response = requests.get(search_url, timeout=10)
        result = response.json()
        if result and len(result) > 0:
            song_id = result[0]['id']
            lyrics_url = f"https://api.i-meto.com/meting/api?server=netease&type=lyric&id={song_id}"
            lyrics_response = requests.get(lyrics_url, timeout=10)
            lyrics_data = lyrics_response.json()
            if lyrics_data and 'lyric' in lyrics_data:
                return lyrics_data['lyric']
    except Exception as e:
        print(f"  Meting API失败: {e}")
    return None

def fetch_lyrics_from_kugou(title, artist):
    try:
        search_url = f"http://mobilecdn.kugou.com/api/v3/search/song?keyword={title} {artist}&page=1&pagesize=1"
        response = requests.get(search_url, timeout=10)
        result = response.json()
        if result.get('data') and result['data'].get('lists'):
            song_info = result['data']['lists'][0]
            hash_id = song_info.get('hash')
            if hash_id:
                lyrics_url = f"http://m.kugou.com/lyric/ajax?hash={hash_id}&id={song_info.get('album_id', '')}"
                lyrics_response = requests.get(lyrics_url, timeout=10)
                lyrics_data = lyrics_response.json()
                if lyrics_data.get('status') == 1 and lyrics_data.get('content'):
                    return lyrics_data['content']
    except Exception as e:
        print(f"  酷狗API失败: {e}")
    return None

def fetch_lyrics_from_gecimi(title, artist):
    try:
        search_url = f"http://gecimi.com/api/lyric/{title}/{artist}"
        response = requests.get(search_url, timeout=10)
        result = response.json()
        if result.get('result') and result['result'].get('lrc'):
            return result['result']['lrc']
    except Exception as e:
        print(f"  歌词迷API失败: {e}")
    return None

def fetch_lyrics(title, artist):
    print(f"  正在尝试多个API源...")
    
    apis = [
        ("Meting", fetch_lyrics_from_meting),
        ("酷狗", fetch_lyrics_from_kugou),
        ("歌词迷", fetch_lyrics_from_gecimi),
    ]
    
    for name, func in apis:
        lyrics = func(title, artist)
        if lyrics and re.search(r'\[\d{2}:\d{2}', lyrics):
            lrc_lines = [l for l in lyrics.split('\n') if l.strip() and re.search(r'\[\d{2}:\d{2}', l)]
            if len(lrc_lines) > 5:
                print(f"  ✓ {name} API 获取成功")
                return lyrics
            else:
                print(f"  ✗ {name} API 歌词太少")
    
    return None

def download_lyrics_for_all_songs():
    songs = Song.objects.all()
    print("=" * 60)
    print("开始下载完整歌词")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    for song in songs:
        title = song.title
        artist = song.artist.name if song.artist else ""
        
        print(f"\n🎵 {title} - {artist}")
        
        current_lines = 0
        if song.lyrics:
            current_lines = len([l for l in song.lyrics.split('\n') if l.strip() and re.search(r'\[\d{2}:\d{2}', l)])
        
        print(f"  当前歌词行数: {current_lines}")
        
        lyrics = fetch_lyrics(title, artist)
        
        if lyrics:
            new_lines = len([l for l in lyrics.split('\n') if l.strip() and re.search(r'\[\d{2}:\d{2}', l)])
            
            if new_lines > current_lines:
                song.lyrics = lyrics
                song.save()
                print(f"  ✓ 更新成功 (新歌词行数: {new_lines})")
                success_count += 1
            else:
                print(f"  ➔ 当前歌词已是最新版本")
        else:
            print(f"  ✗ 所有API都无法获取完整歌词")
            fail_count += 1
    
    print("\n" + "=" * 60)
    print(f"下载完成! 更新成功: {success_count}, 失败: {fail_count}")
    print("=" * 60)

if __name__ == "__main__":
    download_lyrics_for_all_songs()