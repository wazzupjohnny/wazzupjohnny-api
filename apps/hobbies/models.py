from django.core.exceptions import ValidationError
from django.db import models

from apps.common.models import PublishableModel


class Hobby(PublishableModel):
    """Карточка из блока «Когда закрываю ноутбук»."""

    title = models.CharField("Заголовок", max_length=60)
    text = models.TextField("Текст", max_length=300)
    image = models.ImageField(
        "Картинка",
        upload_to="hobbies/",
        help_text="Лучше вертикальная, 4:5. Большое фото уменьшится само",
    )
    image_alt = models.CharField(
        "Описание картинки",
        max_length=200,
        help_text="Что на ней видно. Читают незрячие посетители и поисковики",
    )
    link_label = models.CharField("Текст ссылки", max_length=80, blank=True)
    link_url = models.URLField("Ссылка", blank=True)
    position = models.PositiveSmallIntegerField(
        "Порядок", default=0, help_text="Меньше — раньше в списке"
    )

    class Meta:
        verbose_name = "карточка"
        verbose_name_plural = "карточки «Когда закрываю ноутбук»"
        ordering = ["position", "pk"]

    def __str__(self) -> str:
        return self.title

    def clean(self) -> None:
        if self.link_url and not self.link_label:
            raise ValidationError({"link_label": "Добавьте текст ссылки."})
        if self.link_label and not self.link_url:
            raise ValidationError({"link_url": "Добавьте адрес ссылки."})
