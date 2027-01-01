from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.urls import reverse_lazy
from django.shortcuts import redirect, render
from .forms import SignUpForm, ProfileForm
class UserLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True
class UserLogoutView(LogoutView):
    next_page = reverse_lazy("core:landing")
def register(request):
    if request.user.is_authenticated: return redirect("dashboard:index")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save(); login(request, user); return redirect("dashboard:index")
    return render(request, "accounts/register.html", {"form": form})
@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save(); messages.success(request, "Profile updated."); return redirect("accounts:profile")
    return render(request, "accounts/profile.html", {"form": form})
class UserPasswordChangeView(PasswordChangeView):
    template_name = "accounts/password_change.html"
    success_url = reverse_lazy("accounts:profile")
