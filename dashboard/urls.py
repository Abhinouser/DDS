from django.urls import path
from .views import index,performance
app_name="dashboard"
urlpatterns=[path("",index,name="index"),path("performance/",performance,name="performance")]
