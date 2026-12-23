from datetime import date

import pytest
from django.urls import reverse

from apps.articles.models import Article, ArticleSource
from apps.projects.models import Project, Technology

pytestmark = pytest.mark.django_db


def test_health(client):
    assert client.get(reverse("health")).json() == {"status": "ok"}


def test_project_contract(client, project):
    project.technologies.add(Technology.objects.create(name="React"))

    response = client.get(reverse("project-list"))

    assert response.json() == [
        {
            "slug": "halsa",
            "title": "Halsa",
            "description": "Витамины",
            "year": 2025,
            "liveUrl": "",
            "sourceUrl": "",
            "coverUrl": None,
            "isFeatured": False,
            "technologies": ["React"],
        }
    ]
    assert "public" in response["Cache-Control"]


def test_unpublished_project_is_hidden(client, project):
    Project.objects.update(is_published=False)

    assert client.get(reverse("project-list")).json() == []


def test_projects_do_not_cause_n_plus_one(client, project, django_assert_num_queries):
    Project.objects.create(title="Second", slug="second", description="-", year=2024)

    with django_assert_num_queries(2):
        client.get(reverse("project-list"))


def test_article_detail_contains_body_and_sources(client):
    article = Article.objects.create(
        title="Saga", slug="saga", description="-", body="## Текст", published_on=date(2025, 3, 20)
    )
    ArticleSource.objects.create(article=article, label="Docs", url="https://redux-saga.js.org/")

    data = client.get(reverse("article-detail", args=["saga"])).json()

    assert data["publishedOn"] == "2025-03-20"
    assert data["body"] == "## Текст"
    assert data["readingMinutes"] == 1
    assert data["sources"] == [{"label": "Docs", "url": "https://redux-saga.js.org/"}]


def test_draft_article_is_not_available(client):
    Article.objects.create(title="A", slug="draft", description="-", body="-", is_published=False)

    assert client.get(reverse("article-detail", args=["draft"])).status_code == 404


def test_api_is_read_only(client, project):
    assert client.post(reverse("project-list"), {"title": "x"}).status_code == 405
