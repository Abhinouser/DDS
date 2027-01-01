from django.contrib import admin
from django.urls import include, path
urlpatterns = [path("admin/", admin.site.urls), path("", include("core.urls")), path("accounts/", include("accounts.urls")), path("dashboard/", include("dashboard.urls")), path("detect/url/", include("url_detector.urls")), path("detect/audio/", include("audio_detector.urls")), path("history/", include("analysis_history.urls"))]
