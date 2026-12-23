from rest_framework.generics import ListAPIView, RetrieveAPIView

from apps.common.views import PublicCacheMixin

from .models import Article
from .serializers import ArticlePreviewSerializer, ArticleSerializer


class ArticleListView(PublicCacheMixin, ListAPIView):
    queryset = Article.objects.published()
    serializer_class = ArticlePreviewSerializer


class ArticleDetailView(PublicCacheMixin, RetrieveAPIView):
    queryset = Article.objects.published().prefetch_related("sources")
    serializer_class = ArticleSerializer
    lookup_field = "slug"
