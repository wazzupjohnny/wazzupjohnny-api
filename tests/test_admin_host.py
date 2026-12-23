import pytest

ADMIN_HOST = "admin.example.com"

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def admin_host(settings) -> None:
    settings.ADMIN_HOST = ADMIN_HOST
    settings.ALLOWED_HOSTS = [ADMIN_HOST, "testserver"]


def test_admin_host_serves_admin_from_root(client, admin_client):
    login = client.get("/", headers={"host": ADMIN_HOST})
    index = admin_client.get("/", headers={"host": ADMIN_HOST})

    assert login.url == "/login/?next=/"
    assert index.status_code == 200
    assert 'href="/projects/project/"' in index.text


def test_admin_host_does_not_serve_api(admin_client):
    assert admin_client.get("/api/v1/projects/", headers={"host": ADMIN_HOST}).status_code == 404


def test_api_host_is_unaffected(client):
    assert client.get("/api/v1/projects/").status_code == 200
