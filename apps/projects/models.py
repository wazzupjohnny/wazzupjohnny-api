from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models

from apps.common.models import PublishableModel


class Technology(models.Model):
    name = models.CharField("Название", max_length=50, unique=True)

    class Meta:
        verbose_name = "технология"
        verbose_name_plural = "технологии"
        ordering = ["name"]

    def __str__(self) -> str:
        return self.name


class Project(PublishableModel):
    title = models.CharField("Название", max_length=120)
    slug = models.SlugField("Код", unique=True)
    description = models.TextField("Описание", max_length=600)
    year = models.PositiveSmallIntegerField("Год", validators=[MinValueValidator(2020)])
    live_url = models.URLField("Ссылка на сайт", blank=True)
    source_url = models.URLField("Ссылка на код", blank=True)
    cover = models.ImageField(
        "Обложка", upload_to="projects/", blank=True, help_text="Горизонтальная, 16:10"
    )
    technologies = models.ManyToManyField(
        Technology, verbose_name="Технологии", related_name="projects", blank=True
    )
    is_featured = models.BooleanField(
        "На главной", default=False, help_text="Нужна обложка: на главной проект показан крупно"
    )
    position = models.PositiveSmallIntegerField(
        "Порядок", default=0, help_text="Меньше — выше в списке"
    )

    class Meta:
        verbose_name = "проект"
        verbose_name_plural = "проекты"
        ordering = ["position", "-year", "title"]

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.is_featured and not self.cover:
            raise ValidationError({"cover": "Проекту на главной нужна обложка."})
