from django.contrib import admin
from .models import Song, Artist, Category

class SongAdmin(admin.ModelAdmin):
    list_display = ['title', 'artist', 'category', 'play_count', 'is_new', 'is_hot']
    search_fields = ['title', 'artist__name']
    list_filter = ['category', 'is_new', 'is_hot']
    autocomplete_fields = ['artist', 'category']

class ArtistAdmin(admin.ModelAdmin):
    list_display = ['name']
    search_fields = ['name']

class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'sort_order']
    search_fields = ['name']
    list_editable = ['sort_order']

admin.site.register(Song, SongAdmin)
admin.site.register(Artist, ArtistAdmin)
admin.site.register(Category, CategoryAdmin)
