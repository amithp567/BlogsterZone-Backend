from django.urls import path
from .views import (
    LoginView,
    RegisterView,
    ProfileGetUpdateView,
    LogoutView,
    ChangePassword,
    GoogleLoginView
)
from rest_framework_simplejwt.views import TokenRefreshView


urlpatterns = [
    path('auth/register/', RegisterView.as_view(), name='register'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/logout/', LogoutView.as_view(), name='logout'),
    path('auth/google/', GoogleLoginView.as_view(), name='google-sso'),


    path('profile/', ProfileGetUpdateView.as_view(), name='user-profile'),
    path('password/change/', ChangePassword.as_view(), name='password-change    '),


    path('token/refresh/', TokenRefreshView.as_view())
]