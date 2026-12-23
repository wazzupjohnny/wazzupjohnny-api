from django.urls import path

from .views import PrincipleListView

urlpatterns = [path("", PrincipleListView.as_view(), name="principle-list")]
