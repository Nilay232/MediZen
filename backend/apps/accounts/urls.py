from django.urls import path
from .views import (
    RegisterView, LoginView, TokenRefreshViewWrapper, OTPVerifyView,
    ForgotPasswordView, ResetPasswordView, LogoutView, ProfileView, UpdateFCMTokenView
)

urlpatterns = [
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('refresh/', TokenRefreshViewWrapper.as_view(), name='token_refresh'),
    path('verify-otp/', OTPVerifyView.as_view(), name='verify_otp'),
    path('forgot-password/', ForgotPasswordView.as_view(), name='forgot_password'),
    path('reset-password/', ResetPasswordView.as_view(), name='reset_password'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('profile/', ProfileView.as_view(), name='profile'),
    path('fcm-token/', UpdateFCMTokenView.as_view(), name='fcm_token'),
]