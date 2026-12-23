from io import BytesIO

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from apps.hobbies.images import MAX_SIZE
from apps.hobbies.models import Hobby

pytestmark = pytest.mark.django_db

EXIF_ORIENTATION = 0x0112
ROTATED_90 = 6


@pytest.fixture(autouse=True)
def media_root(settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path


def make_photo(width: int, height: int) -> SimpleUploadedFile:
    exif = Image.Exif()
    exif[EXIF_ORIENTATION] = ROTATED_90
    buffer = BytesIO()
    Image.new("RGB", (width, height)).save(buffer, "JPEG", exif=exif)
    return SimpleUploadedFile("photo.jpg", buffer.getvalue(), content_type="image/jpeg")


def test_contract_and_order(client):
    Hobby.objects.create(title="Вторая", text="-", image="b.webp", image_alt="-", position=2)
    Hobby.objects.create(
        title="Первая",
        text="Текст",
        image="a.webp",
        image_alt="Кошка",
        link_label="Канал",
        link_url="https://example.com/",
        position=1,
    )
    Hobby.objects.create(title="Скрытая", text="-", image="c.webp", is_published=False)

    first, second = client.get(reverse("hobby-list")).json()

    assert first == {
        "title": "Первая",
        "text": "Текст",
        "imageUrl": "http://testserver/media/a.webp",
        "imageAlt": "Кошка",
        "linkLabel": "Канал",
        "linkUrl": "https://example.com/",
    }
    assert second["title"] == "Вторая"


def test_uploaded_photo_is_resized_upright_and_without_metadata(admin_client):
    # Телефон сохраняет фото боком, а поворот пишет в EXIF
    response = admin_client.post(
        reverse("admin:hobbies_hobby_add"),
        {
            "title": "Кофе",
            "text": "Воронка",
            "image": make_photo(4000, 3000),
            "image_alt": "Чашка",
            "position": 1,
            "is_published": "on",
        },
    )

    assert response.status_code == 302
    with Image.open(Hobby.objects.get().image) as image:
        assert image.format == "WEBP"
        assert image.height > image.width
        assert image.width <= MAX_SIZE[0] and image.height <= MAX_SIZE[1]
        assert not image.getexif()


@pytest.mark.parametrize("link", [{"link_label": "Канал"}, {"link_url": "https://example.com/"}])
def test_link_needs_both_label_and_url(link):
    with pytest.raises(ValidationError):
        Hobby(title="-", text="-", image="a.webp", image_alt="-", **link).full_clean()
