from django.urls import path
from django.contrib.auth.views import PasswordChangeDoneView
from .views import register, profile, UserLoginView, UserLogoutView, UserPasswordChangeView
app_name = "accounts"
urlpatterns = [path("register/", register, name="register"), path("login/", UserLoginView.as_view(), name="login"), path("logout/", UserLogoutView.as_view(), name="logout"), path("profile/", profile, name="profile"), path("password/", UserPasswordChangeView.as_view(), name="password_change"), path("password/done/", PasswordChangeDoneView.as_view(template_name="accounts/password_done.html"), name="password_change_done")]
