from django.db import models
from apps.music.models import Song

class OfficialPlaylist(models.Model):
    name = models.CharField(max_length=200, verbose_name='歌单名称')
    description = models.TextField(blank=True, null=True, verbose_name='歌单描述')
    cover_url = models.CharField(max_length=500, blank=True, null=True, verbose_name='封面图片URL')
    songs = models.ManyToManyField(Song, related_name='official_playlists', verbose_name='歌曲')
    play_count = models.IntegerField(default=0, verbose_name='播放次数')
    favorite_count = models.IntegerField(default=0, verbose_name='收藏次数')
    sort_order = models.IntegerField(default=0, verbose_name='排序顺序')
    is_deleted = models.BooleanField(default=False, verbose_name='逻辑删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '官方精选歌单'
        verbose_name_plural = '官方精选歌单'
        ordering = ['sort_order']

    def __str__(self):
        return self.name

    @property
    def song_count(self):
        return self.songs.count()

class UserPlaylist(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='userplaylists', verbose_name='用户')
    name = models.CharField(max_length=200, verbose_name='歌单名称')
    description = models.TextField(blank=True, null=True, verbose_name='歌单描述')
    cover_url = models.CharField(max_length=500, blank=True, null=True, verbose_name='封面图片URL')
    songs = models.ManyToManyField(Song, related_name='user_playlists', verbose_name='歌曲')
    is_deleted = models.BooleanField(default=False, verbose_name='逻辑删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '用户自建歌单'
        verbose_name_plural = '用户自建歌单'

    def __str__(self):
        return f'{self.user.username}的{self.name}'

    @property
    def song_count(self):
        return self.songs.count()
