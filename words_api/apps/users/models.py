from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    avatar = models.CharField(max_length=255, blank=True, null=True, verbose_name='头像URL')
    total_listen_count = models.IntegerField(default=0, verbose_name='累计听歌数量')
    
    is_vip = models.BooleanField(default=False, verbose_name='是否VIP')
    vip_expire_time = models.DateTimeField(null=True, blank=True, verbose_name='VIP过期时间')
    vip_level = models.IntegerField(default=0, verbose_name='VIP等级(0普通,1VIP,2SVIP)')

    class Meta:
        verbose_name = '用户扩展信息'
        verbose_name_plural = '用户扩展信息'

    def __str__(self):
        return f'{self.user.username}的个人资料'

    def has_vip(self):
        if not self.is_vip or not self.vip_expire_time:
            return False
        return self.vip_expire_time > timezone.now()

@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    if created:
        UserProfile.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    instance.profile.save()
