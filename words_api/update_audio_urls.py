#!/usr/bin/env python3
"""更新已有数据库歌曲的 audio_url 为真实可用的测试音频地址。

用法：在 words_api 目录下运行
    python update_audio_urls.py

说明：init_data.py 原本的 audio_url 全是 example.com 占位假地址，
音频无法播放。本脚本把数据库中已存在的歌曲 audio_url 更新为
真实可访问的公共测试音频（SoundHelix），用于验证播放链路。
生产环境请替换为你自己的音频源。
"""
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Song

# 歌曲标题 -> 真实音频地址（按 init_data.py 顺序对应）
URL_MAP = {
    '无人的岛': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3',
    '青花瓷': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
    '暮色回响': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3',
    '一程山路': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3',
    '萤火虫之夜': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3',
    '星河万里': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3',
    '起风了': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3',
    '漠河舞厅': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3',
}


def main():
    print("=" * 60)
    print("更新歌曲 audio_url 为真实可用地址")
    print("=" * 60)
    updated = 0
    for title, url in URL_MAP.items():
        songs = Song.objects.filter(title=title)
        if not songs.exists():
            print(f"[跳过] 未找到歌曲: {title}")
            continue
        for song in songs:
            song.audio_url = url
            song.save(update_fields=['audio_url'])
            print(f"[更新] {song.title} -> {url}")
            updated += 1
    print("=" * 60)
    print(f"完成！共更新 {updated} 首歌曲的 audio_url")
    print("提示：这是公共测试音频，生产环境请替换为你自己的音频源。")
    print("=" * 60)


if __name__ == "__main__":
    main()
