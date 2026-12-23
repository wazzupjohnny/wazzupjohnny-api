from io import BytesIO
from pathlib import PurePath

from django.core.files.base import ContentFile
from django.core.files.uploadedfile import UploadedFile
from PIL import Image, ImageOps

# Карточка шириной до 500 px, берём в два раза больше
MAX_SIZE = (1000, 1250)
QUALITY = 82


def prepare_photo(upload: UploadedFile) -> ContentFile:
    """Сжимает фото в WebP и убирает геометку."""
    upload.seek(0)
    with Image.open(upload) as source:
        photo = ImageOps.exif_transpose(source).convert("RGBA")

    photo.thumbnail(MAX_SIZE)
    buffer = BytesIO()
    photo.save(buffer, "WEBP", quality=QUALITY)
    return ContentFile(buffer.getvalue(), name=f"{PurePath(upload.name).stem}.webp")
