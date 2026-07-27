from django.db import models

class ImageUpload(models.Model):
    IMAGE_TYPE_CHOICES = [
        ('cover', '专辑封面'),
        ('banner', '轮播图'),
        ('avatar', '用户头像'),
        ('playlist', '歌单封面'),
        ('other', '其他'),
    ]
    
    name = models.CharField(max_length=100, verbose_name='图片名称')
    image_type = models.CharField(max_length=20, choices=IMAGE_TYPE_CHOICES, default='other', verbose_name='图片类型')
    image_url = models.CharField(max_length=500, verbose_name='图片URL')
    file_name = models.CharField(max_length=200, verbose_name='文件名')
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name='上传时间')
    is_active = models.BooleanField(default=True, verbose_name='是否启用')
    
    class Meta:
        verbose_name = '上传图片'
        verbose_name_plural = '上传图片'
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return f'{self.name} - {self.image_type}'