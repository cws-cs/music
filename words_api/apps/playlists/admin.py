from django.contrib import admin
from .models import OfficialPlaylist, UserPlaylist

class OfficialPlaylistAdmin(admin.ModelAdmin):
    list_display = ['name', 'song_count', 'play_count', 'favorite_count', 'sort_order']
    search_fields = ['name', 'description']
    list_editable = ['sort_order']
    filter_horizontal = ['songs']

class UserPlaylistAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'song_count']
    search_fields = ['name', 'user__username']
    filter_horizontal = ['songs']

admin.site.register(OfficialPlaylist, OfficialPlaylistAdmin)
admin.site.register(UserPlaylist, UserPlaylistAdmin)
