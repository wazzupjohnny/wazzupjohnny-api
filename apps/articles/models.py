from math import ceil

from django.db import models
from django.utils import timezone

from apps.common.models import PublishableModel

WORDS_PER_MINUTE = 180


class Article(PublishableModel):
    title = models.CharField("Заголовок", max_length=160)
    slug = models.SlugField(
        "Адрес", max_length=100, unique=True, help_text="Часть ссылки: /articles/<адрес>/"
    )
    description = models.CharField(
        "Краткое описание", max_length=250, help_text="Для списка статей и поисковиков"
    )
    body = models.TextField("Текст", help_text="Markdown. Код — в блоках ```tsx")
    published_on = models.DateField("Дата публикации", default=timezone.localdate)

    class Meta:
        verbose_name = "статья"
        verbose_name_plural = "статьи"
        ordering = ["-published_on", "title"]

    def __str__(self) -> str:
        return self.title

    @property
    def reading_minutes(self) -> int:
        return ceil(len(self.body.split()) / WORDS_PER_MINUTE)


class ArticleSource(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name="sources")
    label = models.CharField("Название", max_length=160)
    url = models.URLField("Ссылка")

    class Meta:
        verbose_name = "источник"
        verbose_name_plural = "источники"
        ordering = ["pk"]

    def __str__(self) -> str:
        return self.label
