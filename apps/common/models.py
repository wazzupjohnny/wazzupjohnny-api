from typing import Self

from django.db import models


class PublishableQuerySet(models.QuerySet):
    def published(self) -> Self:
        return self.filter(is_published=True)


class PublishableModel(models.Model):
    """Запись, которую можно подготовить в админке и показать на сайте позже."""

    is_published = models.BooleanField("Показывать на сайте", default=True, db_index=True)
    created_at = models.DateTimeField("Создано", auto_now_add=True)
    updated_at = models.DateTimeField("Изменено", auto_now=True)

    objects = PublishableQuerySet.as_manager()

    class Meta:
        abstract = True
