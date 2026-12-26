from django.core.validators import FileExtensionValidator
from django.db import models, transaction

from apps.common.models import PublishableModel

from .validators import MAX_SIZE_MB, validate_pdf


class Resume(PublishableModel):
    """Резюме для скачивания. Запись одна, меняется только файл."""

    file = models.FileField(
        "Файл",
        upload_to="resume/",
        validators=[FileExtensionValidator(["pdf"]), validate_pdf],
        help_text=f"PDF до {MAX_SIZE_MB} МБ. Новый файл заменит старый",
    )

    class Meta:
        verbose_name = "резюме"
        verbose_name_plural = "резюме"

    def __str__(self) -> str:
        return "Резюме"

    def save(self, *args, **kwargs) -> None:
        old_name = Resume.objects.filter(pk=self.pk).values_list("file", flat=True).first()
        super().save(*args, **kwargs)
        # Старая версия не должна открываться по прямой ссылке
        if old_name and old_name != self.file.name:
            transaction.on_commit(lambda: self.file.storage.delete(old_name))
