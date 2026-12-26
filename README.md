# wazzupjohnny-api

API и админка сайта [wazzupjohnny.ru](https://wazzupjohnny.ru): проекты и статьи.

**Стек:** Python 3.14, Django 6, Django REST Framework, PostgreSQL, uv, Ruff, pytest.

## Запуск

```bash
cp .env.example .env
uv sync
uv run python manage.py migrate
uv run python manage.py import_content   # проекты и статьи из seed/
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Админка — <http://localhost:8000/admin/>.

## API

Только чтение, без авторизации. Черновики (`Показывать на сайте` снято) не отдаются.

| Метод | Адрес | Ответ |
|---|---|---|
| GET | `/api/v1/projects/` | все проекты |
| GET | `/api/v1/articles/` | статьи без текста |
| GET | `/api/v1/articles/<slug>/` | статья с Markdown и источниками |
| GET | `/api/v1/principles/` | блок «Как я пишу код» |
| GET | `/api/v1/hobbies/` | блок «Когда закрываю ноутбук» |
| GET | `/api/v1/resume/` | ссылка, размер и дата резюме или `null` |
| GET | `/api/v1/resume/download/` | сам PDF, адрес не меняется |
| GET | `/health/` | состояние приложения и базы |

`import_content` только добавляет недостающее. Один раздел: `import_content hobbies`.

Адрес статьи задаётся при создании и дальше не редактируется, чтобы не ломать чужие ссылки.

## Устройство

| Каталог | Что внутри |
|---|---|
| `config/` | настройки и маршруты |
| `apps/projects/`, `apps/articles/`, `apps/principles/`, `apps/hobbies/`, `apps/resume/` | модели, сериализаторы, админка |
| `apps/publishing/` | пересборка фронтенда после правок в админке |
| `apps/common/` | общая модель публикации, health, `import_content` |
| `seed/` | начальное содержимое сайта |

Фронтенд — статический. После сохранения в админке бэкенд отправляет в репозиторий сайта событие
`content-updated`, и GitHub Actions пересобирает страницы. Для этого нужны `GITHUB_DISPATCH_TOKEN`
(fine-grained, Contents: write только на репозиторий сайта) и `GITHUB_WEB_REPOSITORY`.

## Проверки

```bash
uv run ruff check . && uv run ruff format --check . && uv run pytest
```
