"""Заполняет базу из seed/. То, что уже есть, не трогает."""

import json
from pathlib import Path

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError, CommandParser
from django.db import transaction

from apps.articles.models import Article, ArticleSource
from apps.hobbies.models import Hobby
from apps.principles.models import Principle
from apps.projects.models import Project, Technology

SEED_DIR = settings.BASE_DIR / "seed"

# Принципы ссылаются на статьи, поэтому идут после них
SECTIONS = {
    "projects": "_import_project",
    "articles": "_import_article",
    "principles": "_import_principle",
    "hobbies": "_import_hobby",
}


def read_json(path: Path) -> list[dict]:
    return json.loads(path.read_text(encoding="utf-8"))


class Command(BaseCommand):
    help = "Добавляет в базу содержимое seed/, не трогая существующие записи"

    def add_arguments(self, parser: CommandParser) -> None:
        parser.add_argument(
            "sections",
            nargs="*",
            help=f"Что добавить: {', '.join(SECTIONS)}. По умолчанию всё",
        )

    @transaction.atomic
    def handle(self, *args, sections: list[str], **options) -> None:
        if unknown := set(sections) - set(SECTIONS):
            raise CommandError(f"Нет таких разделов: {', '.join(sorted(unknown))}")

        for section in SECTIONS:
            if sections and section not in sections:
                continue
            import_record = getattr(self, SECTIONS[section])
            added = sum(map(import_record, read_json(SEED_DIR / f"{section}.json")))
            self.stdout.write(self.style.SUCCESS(f"{section}: добавлено {added}"))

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

    def _import_hobby(self, data: dict) -> bool:
        image = data.pop("image")
        hobby, created = Hobby.objects.get_or_create(title=data.pop("title"), defaults=data)
        if created:
            with (SEED_DIR / "hobbies" / image).open("rb") as file:
                hobby.image.save(image, File(file))
        return created
