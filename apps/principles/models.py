from django.core.exceptions import ValidationError
from django.db import models

from apps.articles.models import Article
from apps.common.models import PublishableModel


class Principle(PublishableModel):
    """Пункт блока «Как я пишу код» со ссылкой на статью или внешний пример."""

    title = models.CharField("Заголовок", max_length=100)
    text = models.TextField("Текст", max_length=400)
    link_label = models.CharField("Текст ссылки", max_length=80, blank=True)
    article = models.ForeignKey(
        Article,
        verbose_name="Статья",
        on_delete=models.SET_NULL,
        related_name="principles",
        null=True,
        blank=True,
        help_text="Пока статья не опубликована, ссылка на сайте скрыта",
    )
    external_url = models.URLField("Внешняя ссылка", blank=True)
    position = models.PositiveSmallIntegerField("Порядок", default=0)

    class Meta:
        verbose_name = "принцип"
        verbose_name_plural = "принципы"
        ordering = ["position", "pk"]

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.article and self.external_url:
            raise ValidationError("Выберите что-то одно: статью или внешнюю ссылку.")
        if (self.article or self.external_url) and not self.link_label:
            raise ValidationError({"link_label": "Добавьте текст ссылки."})
