from rest_framework import serializers
from .models import PlayHistory
from apps.music.serializers import SongSerializer

class PlayHistorySerializer(serializers.ModelSerializer):
    song = SongSerializer(allow_null=True)
    play_time = serializers.DateTimeField(format='%Y-%m-%d %H:%M:%S')

    class Meta:
        model = PlayHistory
        fields = ['id', 'song', 'online_song_id', 'online_title', 'online_artist', 'online_cover', 'online_duration', 'online_source', 'play_time']
