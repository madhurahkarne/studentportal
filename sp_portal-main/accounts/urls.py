from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('resend-otp/', views.resend_otp, name='resend_otp'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
path('reset-password/', views.reset_password_verify, name='reset_password_verify'),
path('forgot-password/', views.forgot_password, name='forgot_password'),
path('reset-password/', views.reset_password_verify, name='reset_password_verify'),
]