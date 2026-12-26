import pytest
from django.urls import reverse

from apps.projects.models import Technology
from apps.publishing import admin as publishing_admin

pytestmark = pytest.mark.django_db


@pytest.fixture
def rebuilds(settings, monkeypatch) -> list[bool]:
    settings.GITHUB_DISPATCH_TOKEN = "token"
    settings.GITHUB_WEB_REPOSITORY = "owner/web"
    calls: list[bool] = []

    def fake_rebuild() -> bool:
        calls.append(True)
        return True

    monkeypatch.setattr(publishing_admin, "request_site_rebuild", fake_rebuild)
    return calls


def test_saving_in_admin_rebuilds_site(admin_client, rebuilds, django_capture_on_commit_callbacks):
    with django_capture_on_commit_callbacks(execute=True):
        admin_client.post(reverse("admin:projects_technology_add"), {"name": "React"})

    assert Technology.objects.filter(name="React").exists()
    assert rebuilds == [True]


def test_rebuild_is_skipped_without_token(
    admin_client, rebuilds, settings, django_capture_on_commit_callbacks
):
    settings.GITHUB_DISPATCH_TOKEN = ""

    with django_capture_on_commit_callbacks(execute=True):
        admin_client.post(reverse("admin:projects_technology_add"), {"name": "React"})

    assert rebuilds == []


@pytest.mark.parametrize(
    "model",
    [
        "projects_project",
        "projects_technology",
        "articles_article",
        "principles_principle",
        "hobbies_hobby",
        "resume_resume",
    ],
)
def test_admin_pages_open(admin_client, model):
    for action in ("changelist", "add"):
        assert admin_client.get(reverse(f"admin:{model}_{action}")).status_code == 200
