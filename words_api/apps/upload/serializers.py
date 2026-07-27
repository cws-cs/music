from rest_framework import serializers
from .models import ImageUpload

class ImageUploadSerializer(serializers.ModelSerializer):
    class Meta:
        model = ImageUpload
        fields = ['id', 'name', 'image_type', 'image_url', 'file_name', 'uploaded_at', 'is_active']