"""将微信文件夹中的 FLAC 音乐转换为 MP3，放入 static/audio/ 目录"""
import os
import soundfile as sf
import numpy as np

# 源文件夹
SRC_DIR = r"D:\微信\xwechat_files\wxid_1bmddnw616ag22_9cbd\msg\file\2026-07"
# 目标文件夹
DST_DIR = os.path.join(os.path.dirname(__file__), "static", "audio")
os.makedirs(DST_DIR, exist_ok=True)

# 歌曲映射: 文件名关键词 -> song_N.mp3
MAPPING = [
    ("无人的岛", 1),
    ("青花瓷", 2),
    ("暮色回响", 3),
    ("一程山路", 4),
    # song_5 萤火虫之夜 - 没有源文件
    ("星河万里", 6),
    ("起风了", 7),
    ("漠河舞厅", 8),
]

# 扫描源文件夹中的所有音频文件
src_files = [f for f in os.listdir(SRC_DIR) if f.endswith(('.flac', '.ogg'))]

converted = 0
for keyword, song_id in MAPPING:
    # 找到匹配的源文件
    matched = None
    for f in src_files:
        if keyword in f and (f.endswith('.flac') or f.endswith('.ogg')):
            matched = f
            break

    if not matched:
        print(f"[SKIP] song_{song_id}: 未找到包含 '{keyword}' 的音频文件")
        continue

    src_path = os.path.join(SRC_DIR, matched)
    dst_path = os.path.join(DST_DIR, f"song_{song_id}.mp3")

    print(f"[CONVERT] song_{song_id}: {matched}")
    try:
        # 读取音频数据
        data, samplerate = sf.read(src_path, dtype='int16')

        # 如果是多声道，取前两个声道（立体声）
        if len(data.shape) > 1 and data.shape[1] > 2:
            data = data[:, :2]
        elif len(data.shape) == 1:
            # 单声道转立体声
            data = np.column_stack([data, data])

        # 写入 MP3
        sf.write(dst_path, data, samplerate, format='MP3', subtype='MPEG_LAYER_III')

        size_mb = os.path.getsize(dst_path) / (1024 * 1024)
        duration = len(data) / samplerate
        print(f"  -> OK: {size_mb:.1f}MB, {duration:.0f}秒, {samplerate}Hz")
        converted += 1
    except Exception as e:
        print(f"  -> FAIL: {e}")

print(f"\n完成: {converted}/{len(MAPPING)} 首歌曲已转换")
print(f"输出目录: {DST_DIR}")
