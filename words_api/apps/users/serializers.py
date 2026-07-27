from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile

class RegisterSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50, min_length=2)
    email = serializers.EmailField()
    password = serializers.CharField(max_length=128, min_length=6, write_only=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError('用户名已存在')
        return value

    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError('邮箱已注册')
        return value

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user

class LoginSerializer(serializers.Serializer):
    username = serializers.CharField(max_length=50, required=False)
    email = serializers.EmailField(required=False)
    password = serializers.CharField(max_length=128, write_only=True)

    def validate(self, data):
        if not data.get('username') and not data.get('email'):
            raise serializers.ValidationError('用户名或邮箱不能为空')
        return data

class UserProfileSerializer(serializers.ModelSerializer):
    username = serializers.CharField(source='user.username')
    email = serializers.EmailField(source='user.email')
    user_id = serializers.IntegerField(source='user.id')
    favorite_count = serializers.SerializerMethodField()
    playlist_count = serializers.SerializerMethodField()
    is_vip = serializers.SerializerMethodField()
    vip_expire_time = serializers.SerializerMethodField()
    vip_level = serializers.SerializerMethodField()

    class Meta:
        model = UserProfile
        fields = ['user_id', 'username', 'email', 'avatar', 'total_listen_count', 'favorite_count', 'playlist_count', 'is_vip', 'vip_expire_time', 'vip_level']

    def get_favorite_count(self, obj):
        return obj.user.favorites.count()

    def get_playlist_count(self, obj):
        return obj.user.userplaylists.count()
    
    def get_is_vip(self, obj):
        return obj.has_vip()
    
    def get_vip_expire_time(self, obj):
        if obj.vip_expire_time:
            return obj.vip_expire_time.strftime('%Y-%m-%d %H:%M:%S')
        return None
    
    def get_vip_level(self, obj):
        return obj.vip_level
