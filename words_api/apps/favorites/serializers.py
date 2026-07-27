from rest_framework import serializers
from .models import SongFavorite
from apps.music.serializers import SongSerializer

class FavoriteSongSerializer(serializers.ModelSerializer):
    song = serializers.SerializerMethodField()

    class Meta:
        model = SongFavorite
        fields = ['song', 'created_at']

    def get_song(self, obj):
        if obj.song:
            serializer = SongSerializer(obj.song, context=self.context)
            data = serializer.data
            data['source'] = 'local'
            return data
        else:
            return {
                'id': obj.online_song_id,
                'title': obj.online_title or '',
                'artist_name': obj.online_artist or '',
                'cover_url': obj.online_cover or '',
                'duration': obj.online_duration or 0,
                'source': obj.online_source or 'netease',
                'audio_url': None
            }

class AddFavoriteSerializer(serializers.Serializer):
    song_id = serializers.CharField()
    source = serializers.CharField(required=False, default='')
    title = serializers.CharField(required=False, default='')
    artist_name = serializers.CharField(required=False, default='')
    cover_url = serializers.CharField(required=False, default='')
    duration = serializers.IntegerField(required=False, default=0)
