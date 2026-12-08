
from rest_framework import viewsets

from .models import DataSource, Dataset, MediaFile, Tag

from .serializers import (
    DataSourceSerializer,
    DatasetSerializer,
    MediaFileSerializer,
    TagSerializer,
)


class DataSourceViewSet(viewsets.ModelViewSet):
    queryset = DataSource.objects.all()
    serializer_class = DataSourceSerializer

    search_fields = ('name', 'description')
    ordering_fields = ('id', 'name')
    ordering = ('name',)


class TagViewSet(viewsets.ModelViewSet):
    queryset = Tag.objects.all()
    serializer_class = TagSerializer

    search_fields = ('name',)
    ordering_fields = ('id', 'name')
    ordering = ('name',)


class DatasetViewSet(viewsets.ModelViewSet):
    serializer_class = DatasetSerializer

    search_fields = (
        'title',
        'description',
        'media_type',
        'license',
        'source__name',
        'tags__name',
    )

    ordering_fields = (
        'id',
        'title',
        'created_at',
        'media_type',
    )

    ordering = ('title',)

    def get_queryset(self):
        queryset = (
            Dataset.objects
            .select_related('source')
            .prefetch_related('tags')
            .all()
        )

        media_type = self.request.query_params.get('media_type')
        source_id = self.request.query_params.get('source')
        tag_name = self.request.query_params.get('tag')

        if media_type:
            queryset = queryset.filter(
                media_type=media_type.lower()
            )

        if source_id:
            if source_id.isdigit():
                queryset = queryset.filter(
                    source_id=int(source_id)
                )
            else:
                return queryset.none()

        if tag_name:
            queryset = queryset.filter(
                tags__name__iexact=tag_name
            )

        return queryset.distinct()


class MediaFileViewSet(viewsets.ModelViewSet):
    serializer_class = MediaFileSerializer

    search_fields = (
        'title',
        'format',
        'dataset__title',
        'transcription',
        'english_transcription',
        'language',
        'intent_class',
    )

    ordering_fields = (
        'id',
        'title',
        'duration',
        'file_size_mb',
        'sampling_rate',
    )

    ordering = ('title',)

    def get_queryset(self):
        queryset = (
            MediaFile.objects
            .select_related('dataset')
            .all()
        )

        dataset_id = self.request.query_params.get('dataset')
        file_format = self.request.query_params.get('format')
        language = self.request.query_params.get('language')
        intent = self.request.query_params.get('intent')

        if dataset_id:
            if dataset_id.isdigit():
                queryset = queryset.filter(
                    dataset_id=int(dataset_id)
                )
            else:
                return queryset.none()

        if file_format:
            queryset = queryset.filter(
                format__iexact=file_format
            )

        if language:
            queryset = queryset.filter(
                language__iexact=language
            )

        if intent:
            queryset = queryset.filter(
                intent_class__iexact=intent
            )

        return queryset
