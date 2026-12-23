from rest_framework.generics import ListAPIView

from apps.common.views import PublicCacheMixin

from .models import Hobby
from .serializers import HobbySerializer


class HobbyListView(PublicCacheMixin, ListAPIView):
    queryset = Hobby.objects.published()
    serializer_class = HobbySerializer
