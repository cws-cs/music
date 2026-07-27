from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.tokens import RefreshToken
from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from .serializers import RegisterSerializer, LoginSerializer, UserProfileSerializer
from .models import UserProfile
from utils.response import success_response, error_response
from django.utils import timezone
from datetime import timedelta

class RegisterView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            return Response(success_response({
                'user_id': user.id,
                'username': user.username,
                'email': user.email,
                'access_token': str(refresh.access_token),
                'refresh_token': str(refresh),
            }, '注册成功'))
        errors = list(serializer.errors.values())[0][0] if serializer.errors else '注册失败'
        return Response(error_response(errors))

class LoginView(APIView):
    permission_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        if serializer.is_valid():
            username = serializer.validated_data.get('username')
            email = serializer.validated_data.get('email')
            password = serializer.validated_data['password']
            
            try:
                if email:
                    user = User.objects.get(email=email)
                elif username:
                    user = User.objects.get(username=username)
                else:
                    return Response(error_response('用户名或邮箱不能为空'))
            except (User.DoesNotExist, User.MultipleObjectsReturned):
                return Response(error_response('用户名或密码错误'))
            
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                refresh = RefreshToken.for_user(user)
                return Response(success_response({
                    'user_id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'access_token': str(refresh.access_token),
                    'refresh_token': str(refresh),
                }, '登录成功'))
            return Response(error_response('用户名或密码错误'))
        errors = list(serializer.errors.values())[0][0] if serializer.errors else '登录失败'
        return Response(error_response(errors))

class LogoutView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        try:
            refresh_token = request.data.get('refresh')
            if refresh_token:
                token = RefreshToken(refresh_token)
                token.blacklist()
            return Response(success_response(message='退出成功'))
        except Exception as e:
            return Response(success_response(message='退出成功'))

class ProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response(success_response(serializer.data))
        except UserProfile.DoesNotExist:
            profile = UserProfile.objects.create(user=request.user)
            serializer = UserProfileSerializer(profile)
            return Response(success_response(serializer.data))

    def patch(self, request):
        try:
            profile = UserProfile.objects.get(user=request.user)
            avatar_url = request.data.get('avatar_url')
            if avatar_url:
                profile.avatar = avatar_url
                profile.save()
            serializer = UserProfileSerializer(profile)
            return Response(success_response(serializer.data, '更新成功'))
        except UserProfile.DoesNotExist:
            return Response(error_response('用户不存在'))


class VipPurchaseView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        plan = request.data.get('plan', '')
        plan_days = {
            'month': 30,
            'half_year': 180,
            'year': 365
        }
        
        if plan not in plan_days:
            return Response(error_response('无效的套餐', 400))
        
        profile = request.user.profile
        days = plan_days[plan]
        
        if profile.has_vip():
            profile.vip_expire_time += timedelta(days=days)
        else:
            profile.vip_expire_time = timezone.now() + timedelta(days=days)
        
        profile.is_vip = True
        profile.vip_level = 1
        profile.save()
        
        serializer = UserProfileSerializer(profile)
        return Response(success_response({
            'profile': serializer.data,
            'message': f'成功开通{days}天VIP会员'
        }))


class VipStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        profile = request.user.profile
        serializer = UserProfileSerializer(profile)
        return Response(success_response({
            'is_vip': profile.has_vip(),
            'vip_level': profile.vip_level,
            'vip_expire_time': serializer.data['vip_expire_time']
        }))
