from django.contrib import admin
from .models import SongFavorite

class SongFavoriteAdmin(admin.ModelAdmin):
    list_display = ['user', 'song', 'created_at']
    search_fields = ['user__username', 'song__title']
    list_filter = ['created_at']

admin.site.register(SongFavorite, SongFavoriteAdmin)
