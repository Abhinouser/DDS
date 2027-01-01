from django.urls import path
from .views import detector
app_name="url_detector"
urlpatterns=[path("",detector,name="detect")]
