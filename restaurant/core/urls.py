from django.urls import path
from django.contrib.auth import views as auth_views

from .views import *
urlpatterns = [
    path("",index,name="index"),
    path("about/",about,name="about"),
    path("contact/",contact,name="contact"),
    path("testemonial/",testemonial,name="testemonial"),
    path("services/",service,name="service"),
    path("menu/",menu,name="menu"),
    # auth part ------>
    path("register/",register,name="register"),
    path("login/",log_in,name="log_in"),
    path("logout/",log_out,name="log_out"),
    path("email_verify/",email_verify,name="email_verify"),
    path("password_change/",password_change,name="password_change"),
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='accounts/password_reset.html',html_email_template_name="accounts/email_send_token.html"), name='password_reset'),
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password_reset_confirm/<uidb64>/<token>/',auth_views.PasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password_reset_complete/', auth_views.PasswordResetCompleteView.as_view(), name='password_reset_complete'),

    
      
]
