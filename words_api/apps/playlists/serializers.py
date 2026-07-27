from rest_framework import serializers
from .models import OfficialPlaylist, UserPlaylist
from apps.music.serializers import SongSerializer

class OfficialPlaylistSerializer(serializers.ModelSerializer):
    song_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = OfficialPlaylist
        fields = ['id', 'name', 'description', 'cover_url', 'song_count', 'play_count', 'favorite_count']

class OfficialPlaylistDetailSerializer(serializers.ModelSerializer):
    song_count = serializers.IntegerField(read_only=True)
    songs = SongSerializer(many=True)

    class Meta:
        model = OfficialPlaylist
        fields = ['id', 'name', 'description', 'cover_url', 'song_count', 'play_count', 'favorite_count', 'songs']

class UserPlaylistSerializer(serializers.ModelSerializer):
    song_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = UserPlaylist
        fields = ['id', 'name', 'description', 'cover_url', 'song_count']

class UserPlaylistDetailSerializer(serializers.ModelSerializer):
    song_count = serializers.IntegerField(read_only=True)
    songs = SongSerializer(many=True)

    class Meta:
        model = UserPlaylist
        fields = ['id', 'name', 'description', 'cover_url', 'song_count', 'songs']

class CreateUserPlaylistSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserPlaylist
        fields = ['name', 'description']

    def create(self, validated_data):
        return UserPlaylist.objects.create(user=self.context['request'].user, **validated_data)
