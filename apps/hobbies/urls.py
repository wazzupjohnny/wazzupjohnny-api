from django.urls import path

from .views import HobbyListView

urlpatterns = [path("", HobbyListView.as_view(), name="hobby-list")]
