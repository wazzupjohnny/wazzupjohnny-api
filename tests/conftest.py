import pytest
from django.contrib.auth.models import User
from django.test import Client

from apps.projects.models import Project


@pytest.fixture
def project(db) -> Project:
    return Project.objects.create(title="Halsa", slug="halsa", description="Витамины", year=2025)


@pytest.fixture
def admin_client(db) -> Client:
    client = Client()
    client.force_login(User.objects.create_superuser("admin", password="test"))
    return client
