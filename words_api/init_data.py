#!/usr/bin/env python3
import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'words_api.settings')
django.setup()

from apps.music.models import Artist, Category, Song
from apps.playlists.models import OfficialPlaylist

REAL_LYRICS = {
    '可惜没如果': """[00:00.00]假如把犯得起的错
[00:04.50]能错的都错过
[00:08.80]应该还来得及去悔过
[00:13.20]假如没把一切说破
[00:17.50]那一场小风波
[00:21.80]将一笑带过
[00:26.20]在感情面前
[00:28.50]讲什么自我
[00:30.80]要得过且过
[00:33.00]才好过
[00:37.50]全都怪我
[00:41.80]不该沉默时沉默
[00:46.20]该勇敢时软弱
[00:50.50]如果不是我
[00:54.80]误会自己洒脱
[00:59.20]让我们难过
[01:03.50]可当初的你
[01:07.80]和现在的我
[01:12.20]假如重来过
[01:16.50]倘若那天
[01:18.80]把该说的话好好说
[01:23.20]该体谅的不执着
[01:27.50]如果那天我
[01:31.80]不受情绪挑拨
[01:36.20]你会怎么做
[01:40.50]那么多如果
[01:44.80]可能如果我
[01:49.20]可惜没如果
[01:53.50]没有你和我""",
    
    '青花瓷': """[00:00.00]素胚勾勒出青花笔锋浓转淡
[00:05.50]瓶身描绘的牡丹一如你初妆
[00:11.00]冉冉檀香透过窗心事我了然
[00:16.50]宣纸上走笔至此搁一半
[00:22.00]釉色渲染仕女图韵味被私藏
[00:27.50]而你嫣然的一笑如含苞待放
[00:33.00]你的美一缕飘散
[00:35.50]去到我去不了的地方
[00:41.00]天青色等烟雨
[00:43.50]而我在等你
[00:46.00]炊烟袅袅升起
[00:48.50]隔江千万里
[00:51.00]在瓶底书汉隶仿前朝的飘逸
[00:56.50]就当我为遇见你伏笔
[01:02.00]天青色等烟雨
[01:04.50]而我在等你
[01:07.00]月色被打捞起
[01:09.50]晕开了结局
[01:12.00]如传世的青花瓷自顾自美丽
[01:17.50]你眼带笑意""",
    
    '花海': """[00:00.00]不要你离开
[00:04.50]距离隔不开
[00:09.00]思念变成海
[00:13.50]在窗外进不来
[00:18.00]原谅说太快
[00:22.50]爱成了阻碍
[00:27.00]手中的风筝
[00:31.50]放太快回不来
[00:36.00]不要你离开
[00:40.50]回忆划不开
[00:45.00]欠你的宠爱
[00:49.50]我在等待重来
[00:54.00]天空仍灿烂
[00:58.50]她爱着大海
[01:03.00]情歌被打败
[01:07.50]爱已不存在""",
    
    '平凡的一天': """[00:00.00]每个早晨七点半就自然醒
[00:05.50]风铃响起又是一天云很轻
[00:11.00]晒好的衣服味道很安心
[00:16.50]一切都是柔软又宁静
[00:22.00]每个路口花都开在阳光里
[00:27.50]小店门前传来好听的恋曲
[00:33.00]不用太久就能走到目的地
[00:38.50]人来人往里满是善意
[00:44.00]这是最平凡的一天啊
[00:49.50]也期待着最美好的明天
[00:55.00]不追不赶慢慢走回家
[01:00.50]就这样虚度着年华
[01:06.00]没牵挂
[01:11.50]只有晚风轻拂着脸颊""",
    
    '十年': """[00:00.00]如果那两个字没有颤抖
[00:05.50]我不会发现我难受
[00:11.00]怎么说出口
[00:13.50]也不过是分手
[00:17.50]如果对于明天没有要求
[00:23.00]牵牵手就像旅游
[00:28.50]成千上万个门口
[00:31.00]总有一个人要先走
[00:35.50]怀抱既然不能逗留
[00:41.00]何不在离开的时候
[00:46.50]一边享受一边泪流
[00:52.00]十年之前
[00:54.50]我不认识你
[00:57.00]你不属于我
[01:00.00]我们还是一样
[01:02.50]陪在一个陌生人左右
[01:07.00]走过渐渐熟悉的街头
[01:12.50]十年之后
[01:15.00]我们是朋友
[01:17.50]还可以问候
[01:20.50]只是那种温柔
[01:23.00]再也找不到拥抱的理由""",
    
    '多远都要在一起': """[00:00.00]想听你说
[00:03.50]说你还在
[00:07.00]等着我
[00:10.50]在某个角落
[00:14.00]想听你说
[00:17.50]说你还爱
[00:21.00]我像从前一样
[00:24.50]爱着我
[00:28.00]爱能克服远距离
[00:32.50]多远都要在一起
[00:37.00]你已经不再存在我世界里
[00:42.50]请不要离开我的回忆
[00:47.00]想你说
[00:50.50]说你还在
[00:54.00]等着我
[00:57.50]在某个角落""",
    
    '明天过后': """[00:00.00]没有星星的夜空
[00:05.50]没有话题能补充
[00:11.00]太多承诺从指缝中溜走
[00:16.50]不敢奢求什么
[00:22.00]回忆将我们扣留
[00:27.50]一瞬间亲吻的时候
[00:33.00]一切就好像轮回般朦胧
[00:38.50]心动渐渐的失控
[00:44.00]是否两个人足够捕捉爱的镜头
[00:49.50]闭上了眼睛记得你的笑容
[00:55.00]幸福的从容将灵魂都掏空
[01:00.50]享受一分钟的感动
[01:06.00]是否爱上一个人不问明天过后
[01:11.50]山明和水秀不比你有看头
[01:17.00]牵着你的手一直走到最后
[01:22.50]这一刻怎么回头""",
    
    '年少有为': """[00:00.00]假如我年少有为不自卑
[00:05.50]懂得什么是珍贵
[00:11.00]那些美梦
[00:13.50]没给你我一生有愧
[00:17.50]假如我年少有为知进退
[00:23.00]才不会让你替我受罪
[00:28.50]婚礼上多喝几杯
[00:31.00]和你现在那位
[00:35.50]假如我年少有为不自卑
[00:41.00]尝过后悔的滋味
[00:46.50]金钱地位
[00:49.00]搏到了却好想退回
[00:53.50]假如我年少有为知进退
[00:59.00]才不会让你替我受罪
[01:04.50]婚礼上多喝几杯
[01:07.00]祝我年少有为""",
}

def create_artists():
    artists = [
        {'name': '林俊杰', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20JJ%20Lin&image_size=square'},
        {'name': '周杰伦', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20jay%20style&image_size=square'},
        {'name': '邓紫棋', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20female%20singer%20GEM&image_size=square'},
        {'name': '毛不易', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20gentle&image_size=square'},
        {'name': '陈奕迅', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20eason&image_size=square'},
        {'name': '张杰', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20Jason%20Zhang&image_size=square'},
        {'name': '李荣浩', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20male%20singer%20Li%20Ronghao&image_size=square'},
        {'name': '柳爽', 'avatar': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=male%20singer%20folk&image_size=square'},
    ]
    
    created = []
    for artist_data in artists:
        artist, _ = Artist.objects.get_or_create(name=artist_data['name'], defaults=artist_data)
        created.append(artist)
        print(f"创建歌手: {artist.name}")
    return created

def create_categories():
    categories = [
        {'name': '流行', 'icon': '🎵', 'sort_order': 1},
        {'name': '古风', 'icon': '🎸', 'sort_order': 2},
        {'name': '轻音乐', 'icon': '🎧', 'sort_order': 3},
        {'name': '治愈', 'icon': '💖', 'sort_order': 4},
        {'name': '电子', 'icon': '⚡', 'sort_order': 5},
        {'name': '摇滚', 'icon': '🥁', 'sort_order': 6},
        {'name': '民谣', 'icon': '🎻', 'sort_order': 7},
        {'name': '经典', 'icon': '💿', 'sort_order': 8},
    ]
    
    created = []
    for cat_data in categories:
        cat, _ = Category.objects.get_or_create(name=cat_data['name'], defaults=cat_data)
        created.append(cat)
        print(f"创建分类: {cat.name}")
    return created

def create_songs(artists, categories):
    songs_data = [
        {
            'title': '可惜没如果',
            'artist': artists[0],
            'category': categories[0],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20sad%20love%20blue%20rain&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-1.mp3',
            'lyrics': REAL_LYRICS.get('可惜没如果'),
            'duration': 298,
            'play_count': 1250000,
            'is_hot': True,
            'is_new': True,
        },
        {
            'title': '青花瓷',
            'artist': artists[1],
            'category': categories[1],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20traditional%20chinese%20porcelain&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-2.mp3',
            'lyrics': REAL_LYRICS.get('青花瓷'),
            'duration': 299,
            'play_count': 5680000,
            'is_hot': True,
            'is_new': False,
        },
        {
            'title': '花海',
            'artist': artists[1],
            'category': categories[0],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20flower%20sea%20colorful&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-3.mp3',
            'lyrics': REAL_LYRICS.get('花海'),
            'duration': 265,
            'play_count': 890000,
            'is_hot': True,
            'is_new': True,
        },
        {
            'title': '平凡的一天',
            'artist': artists[3],
            'category': categories[3],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20ordinary%20day%20warm%20sunshine&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-4.mp3',
            'lyrics': REAL_LYRICS.get('平凡的一天'),
            'duration': 281,
            'play_count': 720000,
            'is_hot': False,
            'is_new': False,
        },
        {
            'title': '十年',
            'artist': artists[4],
            'category': categories[7],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20melancholy%20rainy%20blue&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-5.mp3',
            'lyrics': REAL_LYRICS.get('十年'),
            'duration': 205,
            'play_count': 8500000,
            'is_hot': True,
            'is_new': False,
        },
        {
            'title': '多远都要在一起',
            'artist': artists[2],
            'category': categories[0],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20love%20distance%20purple%20stars&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-6.mp3',
            'lyrics': REAL_LYRICS.get('多远都要在一起'),
            'duration': 218,
            'play_count': 650000,
            'is_hot': False,
            'is_new': True,
        },
        {
            'title': '明天过后',
            'artist': artists[5],
            'category': categories[0],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20tomorrow%20warm%20light&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-7.mp3',
            'lyrics': REAL_LYRICS.get('明天过后'),
            'duration': 238,
            'play_count': 4200000,
            'is_hot': True,
            'is_new': False,
        },
        {
            'title': '年少有为',
            'artist': artists[6],
            'category': categories[6],
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=music%20album%20cover%20youth%20regret%20warm%20guitar&image_size=square',
            'audio_url': 'https://www.soundhelix.com/examples/mp3/SoundHelix-Song-8.mp3',
            'lyrics': REAL_LYRICS.get('年少有为'),
            'duration': 265,
            'play_count': 3800000,
            'is_hot': True,
            'is_new': False,
        },
    ]
    
    created = []
    for song_data in songs_data:
        song, created_flag = Song.objects.get_or_create(title=song_data['title'], artist=song_data['artist'], defaults=song_data)
        
        if not created_flag and song_data['lyrics']:
            song.lyrics = song_data['lyrics']
            song.save()
            print(f"更新歌词: {song.title} - {song.artist.name}")
        
        created.append(song)
        print(f"创建歌曲: {song.title} - {song.artist.name}")
    return created

def create_official_playlists(songs):
    playlists_data = [
        {
            'name': '年度热门精选',
            'description': '汇集年度最热门歌曲，带你感受音乐的魅力',
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=pop%20music%20playlist%20colorful%20vibrant&image_size=square',
            'play_count': 1250000,
            'favorite_count': 83000,
            'sort_order': 1,
            'songs': songs[:3],
        },
        {
            'name': '古风韵味',
            'description': '传承经典，感受古风音乐的独特魅力',
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=chinese%20ancient%20style%20music%20elegant&image_size=square',
            'play_count': 780000,
            'favorite_count': 56000,
            'sort_order': 2,
            'songs': [songs[1]],
        },
        {
            'name': '睡前治愈系',
            'description': '放松身心，安然入睡',
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=calm%20relaxing%20music%20nature%20forest&image_size=square',
            'play_count': 1560000,
            'favorite_count': 120000,
            'sort_order': 3,
            'songs': songs[3:5],
        },
        {
            'name': '运动燃曲',
            'description': '燃烧卡路里，释放你的能量',
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=workout%20fitness%20music%20energetic%20orange&image_size=square',
            'play_count': 620000,
            'favorite_count': 45000,
            'sort_order': 4,
            'songs': songs[5:],
        },
        {
            'name': '经典怀旧',
            'description': '重温那些年的经典旋律',
            'cover_url': 'https://trae-api-cn.mchost.guru/api/ide/v1/text_to_image?prompt=retro%20classic%20music%20vintage%20warm&image_size=square',
            'play_count': 980000,
            'favorite_count': 72000,
            'sort_order': 5,
            'songs': [songs[1], songs[6], songs[7]],
        },
    ]
    
    for pl_data in playlists_data:
        pl, _ = OfficialPlaylist.objects.get_or_create(name=pl_data['name'], defaults={k: v for k, v in pl_data.items() if k != 'songs'})
        if 'songs' in pl_data:
            pl.songs.add(*pl_data['songs'])
        print(f"创建官方歌单: {pl.name}")

def main():
    print("\n" + "="*60)
    print("初始化音乐数据")
    print("="*60)
    
    print("\n1. 创建歌手...")
    artists = create_artists()
    
    print("\n2. 创建曲风分类...")
    categories = create_categories()
    
    print("\n3. 创建歌曲...")
    songs = create_songs(artists, categories)
    
    print("\n4. 创建官方歌单...")
    create_official_playlists(songs)
    
    print("\n" + "="*60)
    print("数据初始化完成!")
    print("="*60)
    print(f"共创建: {len(artists)} 个歌手")
    print(f"共创建: {len(categories)} 个分类")
    print(f"共创建: {len(songs)} 首歌曲")
    print(f"共创建: {OfficialPlaylist.objects.count()} 个官方歌单")

if __name__ == "__main__":
    main()
