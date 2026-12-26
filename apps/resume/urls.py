from django.urls import path

from .views import ResumeDownloadView, ResumeView

urlpatterns = [
    path("", ResumeView.as_view(), name="resume"),
    path("download/", ResumeDownloadView.as_view(), name="resume-download"),
]
