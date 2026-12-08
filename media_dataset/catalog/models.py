
from django.db import models


class DataSource(models.Model):
    name = models.CharField(max_length=150)
    website = models.URLField()
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class Tag(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Dataset(models.Model):
    MEDIA_TYPES = [
        ('audio', 'Audio'),
        ('video', 'Video'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    media_type = models.CharField(max_length=10, choices=MEDIA_TYPES)
    license = models.CharField(max_length=100, blank=True)
    download_url = models.URLField()

    source = models.ForeignKey(
        DataSource,
        on_delete=models.CASCADE,
        related_name='datasets'
    )

    tags = models.ManyToManyField(
        Tag,
        related_name='datasets',
        blank=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class MediaFile(models.Model):
    dataset = models.ForeignKey(
        Dataset,
        on_delete=models.CASCADE,
        related_name='media_files'
    )

    title = models.CharField(max_length=200)
    file_url = models.URLField()
    format = models.CharField(max_length=20)

    duration = models.FloatField(default=0)
    file_size_mb = models.FloatField(default=0)
    sampling_rate = models.PositiveIntegerField(
        null=True,
        blank=True
    )

    transcription = models.TextField(blank=True)
    english_transcription = models.TextField(blank=True)

    intent_class = models.CharField(max_length=50, blank=True)
    language = models.CharField(max_length=20, blank=True)

    def __str__(self):
        return self.title
