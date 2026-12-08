
from django.contrib import admin
from .models import DataSource, Dataset, MediaFile, Tag


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'website')
    search_fields = ('name', 'description')


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id', 'name')
    search_fields = ('name',)


@admin.register(Dataset)
class DatasetAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'media_type',
        'source',
        'license',
        'created_at',
    )

    list_filter = ('media_type', 'source', 'tags')
    search_fields = ('title', 'description', 'license')
    filter_horizontal = ('tags',)


@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'title',
        'dataset',
        'language',
        'intent_class',
        'format',
        'duration',
        'file_size_mb',
        'sampling_rate',
    )

    list_filter = ('format', 'language', 'intent_class')

    search_fields = (
        'title',
        'format',
        'transcription',
        'english_transcription',
        'language',
        'intent_class',
    )
