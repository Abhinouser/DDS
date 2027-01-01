from django.urls import path
from . import views
app_name="core"
urlpatterns=[path("",views.landing,name="landing"),path("about/",views.about,name="about"),path("settings/",views.settings_page,name="settings")]
