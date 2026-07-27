from django.contrib import admin
from .models import PlayHistory

class PlayHistoryAdmin(admin.ModelAdmin):
    list_display = ['user', 'song', 'play_time']
    search_fields = ['user__username', 'song__title']
    list_filter = ['play_time']

admin.site.register(PlayHistory, PlayHistoryAdmin)
