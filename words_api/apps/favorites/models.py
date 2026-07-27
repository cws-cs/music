from django.db import models
from apps.music.models import Song

class SongFavorite(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='favorites', verbose_name='用户')
    song = models.ForeignKey(Song, on_delete=models.CASCADE, related_name='favorited_by', verbose_name='本地歌曲', null=True, blank=True)
    
    online_song_id = models.CharField(max_length=50, null=True, blank=True, verbose_name='在线歌曲ID')
    online_title = models.CharField(max_length=200, null=True, blank=True, verbose_name='在线歌曲标题')
    online_artist = models.CharField(max_length=200, null=True, blank=True, verbose_name='在线歌手')
    online_cover = models.URLField(max_length=500, null=True, blank=True, verbose_name='在线封面')
    online_duration = models.IntegerField(null=True, blank=True, verbose_name='在线时长')
    online_source = models.CharField(max_length=20, null=True, blank=True, verbose_name='在线音源')
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='收藏时间')

    class Meta:
        verbose_name = '歌曲收藏'
        verbose_name_plural = '歌曲收藏'
        ordering = ['-created_at']

    def __str__(self):
        if self.song:
            return f'{self.user.username}收藏了{self.song.title}'
        else:
            return f'{self.user.username}收藏了{self.online_title}'
