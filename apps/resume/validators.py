from django.core.exceptions import ValidationError
from django.core.files import File

MAX_SIZE_MB = 5
PDF_SIGNATURE = b"%PDF-"


def validate_pdf(file: File) -> None:
    """Расширение можно подделать, поэтому смотрим на начало файла."""
    if file.size > MAX_SIZE_MB * 1024 * 1024:
        raise ValidationError(f"Файл больше {MAX_SIZE_MB} МБ.")

    file.seek(0)
    signature = file.read(len(PDF_SIGNATURE))
    file.seek(0)
    if signature != PDF_SIGNATURE:
        raise ValidationError("Это не PDF.")
