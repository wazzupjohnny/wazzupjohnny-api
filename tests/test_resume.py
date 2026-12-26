from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import unquote

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from apps.resume.models import Resume
from apps.resume.validators import MAX_SIZE_MB

pytestmark = pytest.mark.django_db

PDF = b"%PDF-1.7 first"


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path) -> Path:
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


def make_file(content: bytes = PDF, name: str = "cv.pdf") -> SimpleUploadedFile:
    return SimpleUploadedFile(name, content, content_type="application/pdf")


def test_contract(client):
    Resume.objects.create(file=make_file())
    # В Новосибирске уже 27-е
    Resume.objects.update(updated_at=datetime(2026, 12, 26, 20, tzinfo=UTC))

    response = client.get(reverse("resume"))

    assert response.json()["resume"] == {
        "downloadUrl": "http://testserver/api/v1/resume/download/",
        "sizeBytes": len(PDF),
        "updatedOn": "2026-12-27",
    }
    assert "public" in response["Cache-Control"]


def test_download_has_readable_name(client):
    Resume.objects.create(file=make_file())

    response = client.get(reverse("resume-download"))

    assert b"".join(response.streaming_content) == PDF
    assert response["Content-Type"] == "application/pdf"
    assert response["Content-Disposition"].startswith("attachment")
    assert "Евгений Покалюк" in unquote(response["Content-Disposition"])


@pytest.mark.parametrize("hidden", [True, False])
def test_missing_or_hidden_resume(client, hidden):
    if hidden:
        Resume.objects.create(file=make_file(), is_published=False)

    assert client.get(reverse("resume")).json() == {"resume": None}
    assert client.get(reverse("resume-download")).status_code == 404


def test_new_file_replaces_old_one(
    client, admin_client, media_root, django_capture_on_commit_callbacks
):
    admin_client.post(
        reverse("admin:resume_resume_add"), {"file": make_file(), "is_published": "on"}
    )
    resume = Resume.objects.get()

    with django_capture_on_commit_callbacks(execute=True):
        admin_client.post(
            reverse("admin:resume_resume_change", args=[resume.pk]),
            {"file": make_file(b"%PDF-1.7 second"), "is_published": "on"},
        )

    assert len(list((media_root / "resume").iterdir())) == 1
    response = client.get(reverse("resume-download"))
    assert b"".join(response.streaming_content) == b"%PDF-1.7 second"


def test_saving_without_new_file_keeps_it(
    admin_client, media_root, django_capture_on_commit_callbacks
):
    resume = Resume.objects.create(file=make_file())

    with django_capture_on_commit_callbacks(execute=True):
        admin_client.post(reverse("admin:resume_resume_change", args=[resume.pk]), {})

    assert Resume.objects.get().is_published is False
    assert len(list((media_root / "resume").iterdir())) == 1


@pytest.mark.parametrize(
    "file",
    [
        make_file(b"<html>", "cv.pdf"),
        make_file(PDF, "cv.docx"),
        make_file(PDF + b"0" * MAX_SIZE_MB * 1024 * 1024),
    ],
    ids=["не PDF внутри", "другое расширение", "слишком большой"],
)
def test_wrong_file_is_rejected(admin_client, file):
    file.seek(0)
    response = admin_client.post(reverse("admin:resume_resume_add"), {"file": file})

    assert response.status_code == 200
    assert response.context["errors"]
    assert not Resume.objects.exists()


def test_only_one_resume(admin_client):
    add_url = reverse("admin:resume_resume_add")
    assert admin_client.get(add_url).status_code == 200

    Resume.objects.create(file=make_file())

    assert admin_client.get(add_url).status_code == 403
