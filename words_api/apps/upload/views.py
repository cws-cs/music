import os
import uuid
from django.conf import settings
from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.decorators import action
from .models import ImageUpload
from .serializers import ImageUploadSerializer

class ImageUploadViewSet(viewsets.ModelViewSet):
    queryset = ImageUpload.objects.all()
    serializer_class = ImageUploadSerializer
    
    def get_permissions(self):
        if self.action == 'upload':
            return [IsAuthenticated()]
        return [AllowAny()]
    
    def create(self, request):
        return Response({'detail': '请使用 /upload/image/ 接口上传图片'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(methods=['post'], detail=False, url_path='image')
    def upload_image(self, request):
        file = request.FILES.get('file')
        if not file:
            return Response({'detail': '请选择要上传的图片'}, status=status.HTTP_400_BAD_REQUEST)
        
        allowed_types = ['image/jpeg', 'image/png', 'image/jpg', 'image/gif']
        if file.content_type not in allowed_types:
            return Response({'detail': '不支持的图片格式，支持 JPG、PNG、GIF'}, status=status.HTTP_400_BAD_REQUEST)
        
        max_size = 5 * 1024 * 1024
        if file.size > max_size:
            return Response({'detail': '图片大小不能超过 5MB'}, status=status.HTTP_400_BAD_REQUEST)
        
        ext = os.path.splitext(file.name)[1]
        new_filename = f'{uuid.uuid4().hex}{ext}'
        
        image_type = request.data.get('image_type', 'other')
        
        save_path = os.path.join(settings.MEDIA_ROOT, image_type)
        os.makedirs(save_path, exist_ok=True)
        
        full_path = os.path.join(save_path, new_filename)
        with open(full_path, 'wb') as destination:
            for chunk in file.chunks():
                destination.write(chunk)
        
        image_url = f'{settings.MEDIA_URL}{image_type}/{new_filename}'
        
        name = request.data.get('name', file.name)
        upload = ImageUpload.objects.create(
            name=name,
            image_type=image_type,
            image_url=image_url,
            file_name=new_filename
        )
        
        return Response({
            'id': upload.id,
            'name': upload.name,
            'image_type': upload.image_type,
            'image_url': image_url,
            'uploaded_at': upload.uploaded_at
        }, status=status.HTTP_201_CREATED)
    
    @action(methods=['get'], detail=False, url_path='list')
    def list_images(self, request):
        image_type = request.query_params.get('type')
        queryset = ImageUpload.objects.filter(is_active=True)
        if image_type:
            queryset = queryset.filter(image_type=image_type)
        serializer = ImageUploadSerializer(queryset, many=True)
        return Response({'results': serializer.data})
    
    @action(methods=['delete'], detail=True, url_path='delete')
    def delete_image(self, request, pk=None):
        try:
            upload = ImageUpload.objects.get(pk=pk)
            file_path = os.path.join(settings.MEDIA_ROOT, upload.image_type, upload.file_name)
            if os.path.exists(file_path):
                os.remove(file_path)
            upload.is_active = False
            upload.save()
            return Response({'detail': '删除成功'}, status=status.HTTP_200_OK)
        except ImageUpload.DoesNotExist:
            return Response({'detail': '图片不存在'}, status=status.HTTP_404_NOT_FOUND)