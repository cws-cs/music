from django.db import models

class Artist(models.Model):
    name = models.CharField(max_length=100, verbose_name='歌手名称')
    avatar = models.CharField(max_length=255, blank=True, null=True, verbose_name='歌手头像')
    description = models.TextField(blank=True, null=True, verbose_name='歌手简介')
    is_deleted = models.BooleanField(default=False, verbose_name='逻辑删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '歌手'
        verbose_name_plural = '歌手'

    def __str__(self):
        return self.name

class Category(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name='分类名称')
    icon = models.CharField(max_length=100, blank=True, null=True, verbose_name='分类图标')
    sort_order = models.IntegerField(default=0, verbose_name='排序顺序')
    is_deleted = models.BooleanField(default=False, verbose_name='逻辑删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '曲风分类'
        verbose_name_plural = '曲风分类'
        ordering = ['sort_order']

    def __str__(self):
        return self.name

class Song(models.Model):
    title = models.CharField(max_length=200, verbose_name='歌曲名称')
    artist = models.ForeignKey(Artist, on_delete=models.CASCADE, related_name='songs', verbose_name='歌手')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='songs', verbose_name='曲风分类')
    cover_url = models.CharField(max_length=500, blank=True, null=True, verbose_name='封面图片URL')
    audio_url = models.CharField(max_length=500, verbose_name='音频文件URL')
    lyrics = models.TextField(blank=True, null=True, verbose_name='LRC歌词内容')
    duration = models.IntegerField(verbose_name='歌曲时长（秒）')
    play_count = models.IntegerField(default=0, verbose_name='播放次数')
    is_new = models.BooleanField(default=False, verbose_name='是否新歌')
    is_hot = models.BooleanField(default=False, verbose_name='是否热门')
    is_deleted = models.BooleanField(default=False, verbose_name='逻辑删除')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='创建时间')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='更新时间')

    class Meta:
        verbose_name = '歌曲'
        verbose_name_plural = '歌曲'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.title} - {self.artist.name}'
