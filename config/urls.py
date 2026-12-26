from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

from apps.common.views import health

admin.site.site_header = "wazzupjohnny.ru"
admin.site.site_title = "wazzupjohnny.ru"
admin.site.index_title = "Управление сайтом"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("health/", health, name="health"),
    path("api/v1/projects/", include("apps.projects.urls")),
    path("api/v1/articles/", include("apps.articles.urls")),
    path("api/v1/principles/", include("apps.principles.urls")),
    path("api/v1/hobbies/", include("apps.hobbies.urls")),
    path("api/v1/resume/", include("apps.resume.urls")),
    # Только для локалки, на сервере картинки отдаёт nginx
    *static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT),
]
