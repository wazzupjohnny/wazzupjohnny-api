import pytest
from django.urls import reverse

from apps.articles.models import Article
from apps.principles.models import Principle

pytestmark = pytest.mark.django_db


@pytest.fixture
def article() -> Article:
    return Article.objects.create(title="Saga", slug="saga", description="-", body="-")


def test_principle_links_only_to_published_article(client, article):
    Principle.objects.create(title="-", text="-", link_label="Статья", article=article)
    url = reverse("principle-list")
    assert client.get(url).json()[0]["articleSlug"] == "saga"

    Article.objects.update(is_published=False)

    assert client.get(url).json()[0]["articleSlug"] is None


def test_article_slug_cannot_be_changed_in_admin(admin_client, article):
    admin_client.post(
        reverse("admin:articles_article_change", args=[article.pk]),
        {
            "title": "Новый заголовок",
            "slug": "changed",
            "description": "-",
            "body": "-",
            "published_on": "2026-01-01",
            "is_published": "on",
            "sources-TOTAL_FORMS": "0",
            "sources-INITIAL_FORMS": "0",
        },
    )

    article.refresh_from_db()
    assert (article.title, article.slug) == ("Новый заголовок", "saga")
