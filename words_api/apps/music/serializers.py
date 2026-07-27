from rest_framework import serializers
from .models import Song, Artist, Category
from apps.favorites.models import SongFavorite

class ArtistSerializer(serializers.ModelSerializer):
    class Meta:
        model = Artist
        fields = ['id', 'name', 'avatar']

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'icon']

class SongSerializer(serializers.ModelSerializer):
    artist_name = serializers.CharField(source='artist.name', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True, allow_null=True)
    audio_url = serializers.SerializerMethodField()

    class Meta:
        model = Song
        fields = ['id', 'title', 'artist_name', 'category_name', 'cover_url', 'audio_url', 'duration']
    
    def get_audio_url(self, obj):
        request = self.context.get('request')
        if not request:
            return obj.audio_url
        host = request.get_host()
        scheme = request.scheme
        return f"{scheme}://{host}/api/v1/music/audio/{obj.id}/"

class SongDetailSerializer(serializers.ModelSerializer):
    artist = ArtistSerializer()
    category = CategorySerializer(read_only=True)
    is_favorite = serializers.SerializerMethodField()
    audio_url = serializers.SerializerMethodField()

    class Meta:
        model = Song
        fields = ['id', 'title', 'artist', 'category', 'cover_url', 'audio_url', 'lyrics', 'duration', 'play_count', 'is_favorite']
    
    def get_audio_url(self, obj):
        request = self.context.get('request')
        if not request:
            return obj.audio_url
        host = request.get_host()
        scheme = request.scheme
        return f"{scheme}://{host}/api/v1/music/audio/{obj.id}/"

    def get_is_favorite(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return SongFavorite.objects.filter(user=request.user, song=obj).exists()
        return False

class RecommendSerializer(serializers.Serializer):
    hot_songs = SongSerializer(many=True)
    new_songs = SongSerializer(many=True)
    categories = CategorySerializer(many=True)
