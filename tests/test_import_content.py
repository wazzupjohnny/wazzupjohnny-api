import json

import pytest
from django.core.management import CommandError, call_command

from apps.articles.models import Article
from apps.common.management.commands.import_content import SEED_DIR
from apps.hobbies.models import Hobby
from apps.principles.models import Principle
from apps.projects.models import Project

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


@pytest.mark.parametrize(
    ("model", "file"),
    [
        (Project, "projects.json"),
        (Article, "articles.json"),
        (Principle, "principles.json"),
        (Hobby, "hobbies.json"),
    ],
)
def test_import_adds_every_seed_record_and_data_is_valid(model, file):
    call_command("import_content")

    assert model.objects.count() == len(json.loads((SEED_DIR / file).read_text(encoding="utf-8")))
    for record in model.objects.all():
        record.full_clean()


def test_repeated_import_preserves_admin_edits():
    call_command("import_content")
    total = Project.objects.count()
    Project.objects.filter(slug="halsa").update(title="Изменено")

    call_command("import_content")

    assert Project.objects.count() == total
    assert Project.objects.get(slug="halsa").title == "Изменено"


def test_import_can_be_limited_to_one_section():
    call_command("import_content", "hobbies")

    assert Hobby.objects.exists()
    assert not Project.objects.exists()


def test_unknown_section_is_rejected():
    with pytest.raises(CommandError):
        call_command("import_content", "unknown")
