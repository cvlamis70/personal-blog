from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.index, name='index'),
    path('privacy', views.privacy, name='privacy'),
    path('register', views.register, name='register'),
    path('login', views.login, name='login'),
    path('logout', views.logout, name='logout'),
    path('account', views.account, name='account'),
    path('change-password', views.change_password, name='change-password'),
    path('account/delete', views.delete_account, name='delete-account'),
    # email confirmation (users/verification.py)
    path('confirm-email/sent', views.confirm_email_sent, name='confirm-email-sent'),
    path('confirm-email/resend', views.resend_confirmation, name='resend-confirmation'),
    path('confirm-email/<uidb64>/<token>/', views.confirm_email, name='confirm-email'),
    path('account/verify-email', views.verify_email, name='verify-email'),
    path('reset_password', auth_views.PasswordResetView.as_view(template_name='users/reset_password.html'), name='reset_password'),
    path('reset_password_done', auth_views.PasswordResetDoneView.as_view(template_name='users/reset_password_done.html'), name='password_reset_done'),
    path('password_reset_confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='users/password_reset_confirm.html'), name='password_reset_confirm'),
    path('password_reset_complete', auth_views.PasswordResetCompleteView.as_view(template_name='users/password_reset_complete.html'), name='password_reset_complete'),
]