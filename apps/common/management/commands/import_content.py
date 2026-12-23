"""Первичное наполнение базы из каталога seed/.

Команда только добавляет недостающее: записи, уже изменённые в админке,
повторный запуск не перезаписывает.
"""

import json
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.articles.models import Article, ArticleSource
from apps.principles.models import Principle
from apps.projects.models import Project, Technology

SEED_DIR = settings.BASE_DIR / "seed"


def read_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Добавляет в базу содержимое seed/, не трогая существующие записи"

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        projects = sum(map(self._import_project, read_json(SEED_DIR / "projects.json")))
        articles = sum(map(self._import_article, read_json(SEED_DIR / "articles.json")))
        # После статей: принципы на них ссылаются.
        principles = sum(map(self._import_principle, read_json(SEED_DIR / "principles.json")))
        self.stdout.write(
            self.style.SUCCESS(
                f"Добавлено: проектов {projects}, статей {articles}, принципов {principles}"
            )
        )

    def _import_project(self, data: dict) -> bool:
        technologies = data.pop("technologies")
        cover = data.pop("cover", None)
        project, created = Project.objects.get_or_create(slug=data.pop("slug"), defaults=data)
        if not created:
            return False

        project.technologies.set(
            [Technology.objects.get_or_create(name=name)[0] for name in technologies]
        )
        if cover:
            with (SEED_DIR / "covers" / cover).open("rb") as file:
                project.cover.save(cover, File(file))
        return True

    def _import_article(self, data: dict) -> bool:
        sources = data.pop("sources")
        slug = data.pop("slug")
        data["body"] = (SEED_DIR / "articles" / f"{slug}.md").read_text(encoding="utf-8")
        article, created = Article.objects.get_or_create(slug=slug, defaults=data)
        if created:
            ArticleSource.objects.bulk_create(
                ArticleSource(article=article, **source) for source in sources
            )
        return created

    def _import_principle(self, data: dict) -> bool:
        if article_slug := data.pop("article", None):
            data["article"] = Article.objects.get(slug=article_slug)
        _, created = Principle.objects.get_or_create(title=data.pop("title"), defaults=data)
        return created
