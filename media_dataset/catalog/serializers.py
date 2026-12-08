
from rest_framework import serializers

from .models import DataSource, Dataset, MediaFile, Tag


class DataSourceSerializer(serializers.ModelSerializer):
    class Meta:
        model = DataSource
        fields = '__all__'


class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = '__all__'


class DatasetSerializer(serializers.ModelSerializer):
    source_name = serializers.CharField(
        source='source.name',
        read_only=True
    )

    tags_names = serializers.StringRelatedField(
        many=True,
        source='tags',
        read_only=True
    )

    class Meta:
        model = Dataset
        fields = (
            'id',
            'title',
            'description',
            'media_type',
            'license',
            'download_url',
            'source',
            'source_name',
            'tags',
            'tags_names',
            'created_at',
        )

        read_only_fields = ('id', 'created_at')


class MediaFileSerializer(serializers.ModelSerializer):
    dataset_title = serializers.CharField(
        source='dataset.title',
        read_only=True
    )

    class Meta:
        model = MediaFile
        fields = (
            'id',
            'dataset',
            'dataset_title',
            'title',
            'file_url',
            'format',
            'duration',
            'file_size_mb',
            'sampling_rate',
            'transcription',
            'english_transcription',
            'intent_class',
            'language',
        )
