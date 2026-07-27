#!/usr/bin/env python3
import os
import sys
import django
import re

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Song

def show_lyrics_details():
    songs = Song.objects.all()
    print("=" * 80)
    print("数据库歌曲歌词详情")
    print("=" * 80)
    
    for song in songs:
        lyrics = song.lyrics or ""
        lines = lyrics.split('\n')
        lrc_lines = [l for l in lines if l.strip() and re.search(r'\[\d{2}:\d{2}', l)]
        
        print(f"\n🎵 {song.title} - {song.artist.name}")
        print("-" * 40)
        print(f"总行数: {len(lines)}")
        print(f"LRC歌词行数: {len(lrc_lines)}")
        
        if lyrics:
            print("\n歌词内容:")
            for i, line in enumerate(lines[:20], 1):
                print(f"  {line}")
            if len(lines) > 20:
                print(f"  ... (还有 {len(lines) - 20} 行)")
        else:
            print("  暂无歌词")

if __name__ == "__main__":
    show_lyrics_details()