
from rest_framework.routers import DefaultRouter

from .views import (
    DataSourceViewSet,
    DatasetViewSet,
    MediaFileViewSet,
    TagViewSet,
)


router = DefaultRouter()

router.register('sources', DataSourceViewSet, basename='source')
router.register('datasets', DatasetViewSet, basename='dataset')
router.register('media-files', MediaFileViewSet, basename='mediafile')
router.register('tags', TagViewSet, basename='tag')


urlpatterns = router.urls
