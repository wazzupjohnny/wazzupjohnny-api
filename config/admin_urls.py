"""Адреса отдельного хоста админки: она открывается сразу от корня."""

from django.contrib import admin
from django.urls import path

urlpatterns = [path("", admin.site.urls)]
