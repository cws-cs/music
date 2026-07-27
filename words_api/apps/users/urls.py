from django.urls import path
from .views import RegisterView, LoginView, LogoutView, ProfileView, VipPurchaseView, VipStatusView

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('vip/purchase/', VipPurchaseView.as_view(), name='vip-purchase'),
    path('vip/status/', VipStatusView.as_view(), name='vip-status'),
]
