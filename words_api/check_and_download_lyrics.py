#!/usr/bin/env python3
import os
import sys
import django
import requests
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Song

def check_lyrics():
    songs = Song.objects.all()
    print("=" * 60)
    print("数据库歌曲歌词状态检查")
    print("=" * 60)
    
    has_no_lyrics = []
    has_lyrics = []
    
    for song in songs:
        lyrics = song.lyrics or ""
        if lyrics.strip():
            line_count = len([l for l in lyrics.split('\n') if l.strip()])
            has_lyrics.append((song.title, line_count))
        else:
            has_no_lyrics.append(song.title)
    
    print(f"\n有歌词的歌曲 ({len(has_lyrics)}首):")
    print("-" * 40)
    for title, count in has_lyrics:
        print(f"✓ {title} (歌词行数: {count})")
    
    print(f"\n无歌词的歌曲 ({len(has_no_lyrics)}首):")
    print("-" * 40)
    for title in has_no_lyrics:
        print(f"✗ {title}")
    
    return has_no_lyrics

def fetch_lyrics(title, artist):
    search_urls = [
        f"https://api.i-meto.com/meting/api?server=netease&type=search&keyword={title} {artist}",
        f"https://api.i-meto.com/meting/api?server=tencent&type=search&keyword={title} {artist}",
        f"https://api.i-meto.com/meting/api?server=kugou&type=search&keyword={title} {artist}",
    ]
    
    for url in search_urls:
        try:
            response = requests.get(url, timeout=10)
            result = response.json()
            if result and len(result) > 0:
                song_id = result[0]['id']
                lyrics_url = f"https://api.i-meto.com/meting/api?server=netease&type=lyric&id={song_id}"
                lyrics_response = requests.get(lyrics_url, timeout=10)
                lyrics_data = lyrics_response.json()
                if lyrics_data and 'lyric' in lyrics_data:
                    lrc_lyrics = lyrics_data['lyric']
                    if lrc_lyrics and re.search(r'\[\d{2}:\d{2}', lrc_lyrics):
                        return lrc_lyrics
        except Exception as e:
            print(f"  尝试失败: {e}")
            continue
    
    return None

def download_lyrics(songs_without_lyrics):
    print("\n" + "=" * 60)
    print("开始下载歌词")
    print("=" * 60)
    
    success_count = 0
    fail_count = 0
    
    for title in songs_without_lyrics:
        song = Song.objects.get(title=title)
        artist = song.artist.name if song.artist else ""
        print(f"\n正在下载: {title} - {artist}")
        
        lyrics = fetch_lyrics(title, artist)
        
        if lyrics:
            song.lyrics = lyrics
            song.save()
            line_count = len([l for l in lyrics.split('\n') if l.strip() and re.search(r'\[\d{2}:\d{2}', l)])
            print(f"  ✓ 下载成功 (歌词行数: {line_count})")
            success_count += 1
        else:
            print(f"  ✗ 下载失败")
            fail_count += 1
    
    print("\n" + "=" * 60)
    print(f"下载完成! 成功: {success_count}, 失败: {fail_count}")
    print("=" * 60)

if __name__ == "__main__":
    songs_without_lyrics = check_lyrics()
    
    if songs_without_lyrics:
        download_lyrics(songs_without_lyrics)
    else:
        print("\n所有歌曲都已有歌词!")