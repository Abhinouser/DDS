from django.shortcuts import render
from django.contrib.auth.decorators import login_required
def landing(request): return render(request,"landing.html")
def about(request): return render(request,"core/about.html")
@login_required
def settings_page(request): return render(request,"core/settings.html")
