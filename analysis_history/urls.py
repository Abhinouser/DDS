from django.urls import path
from . import views
app_name = "history"
urlpatterns = [path("", views.history, name="list"), path("clear/", views.clear, name="clear"), path("<int:pk>/", views.detail, name="detail"), path("<int:pk>/delete/", views.delete, name="delete")]
