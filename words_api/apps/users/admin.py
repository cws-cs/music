from django.contrib import admin
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_listen_count']
    search_fields = ['user__username', 'user__email']
    list_filter = ['total_listen_count']

admin.site.register(UserProfile, UserProfileAdmin)
