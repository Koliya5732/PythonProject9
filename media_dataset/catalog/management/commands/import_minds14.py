
import os
import struct

import requests

from django.core.management.base import BaseCommand, CommandError

from catalog.models import DataSource, Dataset, MediaFile, Tag


DATASET_ID = "PolyAI/minds14"
DATASET_URL = "https://huggingface.co/datasets/PolyAI/minds14"
API_URL = "https://datasets-server.huggingface.co/rows"


LANGUAGES = {
    "0": "cs-CZ",
    "1": "de-DE",
    "2": "en-AU",
    "3": "en-GB",
    "4": "en-US",
    "5": "es-ES",
    "6": "fr-FR",
    "7": "it-IT",
    "8": "ko-KR",
    "9": "nl-NL",
    "10": "pl-PL",
    "11": "pt-PT",
    "12": "ru-RU",
    "13": "zh-CN",
}


INTENTS = {
    "0": "abroad",
    "1": "address",
    "2": "app_error",
    "3": "atm_limit",
    "4": "balance",
    "5": "business_loan",
    "6": "card_issues",
    "7": "cash_deposit",
    "8": "direct_debit",
    "9": "freeze",
    "10": "high_value_payment",
    "11": "joint_account",
    "12": "latest_transactions",
    "13": "pay_bill",
}


def read_wav_metadata(content):
    """Read WAV metadata without decoding the audio."""

    if len(content) < 12:
        return None, None

    if content[:4] != b"RIFF" or content[8:12] != b"WAVE":
        return None, None

    position = 12

    sample_rate = None
    byte_rate = None
    data_size = None

    while position + 8 <= len(content):

        chunk_id = content[position:position + 4]

        chunk_size = struct.unpack_from(
            "<I",
            content,
            position + 4
        )[0]

        chunk_start = position + 8

        if chunk_id == b"fmt " and chunk_size >= 16:

            audio_format, channels, sample_rate, byte_rate, block_align, bits = (
                struct.unpack_from(
                    "<HHIIHH",
                    content,
                    chunk_start
                )
            )

        elif chunk_id == b"data":
            data_size = chunk_size

        position = chunk_start + chunk_size + (chunk_size % 2)

    duration = None

    if data_size is not None and byte_rate:
        duration = round(data_size / byte_rate, 3)

    return sample_rate, duration


class Command(BaseCommand):
    help = "Import Minds14 audio dataset from Hugging Face"

    def handle(self, *args, **options):

        self.stdout.write("Connecting to Hugging Face API...")

        params = {
            "dataset": DATASET_ID,
            "config": "all",
            "split": "train",
            "offset": 0,
            "length": 10,
        }

        try:
            response = requests.get(
                API_URL,
                params=params,
                timeout=90
            )
            response.raise_for_status()
            rows = response.json().get("rows", [])

        except requests.RequestException as error:
            raise CommandError(
                f"Failed to connect to Hugging Face: {error}"
            )

        if not rows:
            raise CommandError("No records received.")

        source, _ = DataSource.objects.update_or_create(
            name="Hugging Face",
            defaults={
                "website": "https://huggingface.co/datasets",
                "description": (
                    "Open platform for hosting and sharing "
                    "machine learning datasets."
                ),
            }
        )

        dataset, _ = Dataset.objects.update_or_create(
            title="Minds14 - Multilingual Audio Dataset",
            defaults={
                "description": (
                    "Multilingual audio dataset for speech "
                    "recognition and intent classification. "
                    "Contains speech recordings in 14 languages."
                ),
                "media_type": "audio",
                "license": "CC-BY-4.0",
                "download_url": DATASET_URL,
                "source": source,
            }
        )

        tag_names = [
            "Audio",
            "Speech Recognition",
            "Multilingual",
        ]

        tags = []

        for name in tag_names:
            tag, _ = Tag.objects.get_or_create(name=name)
            tags.append(tag)

        dataset.tags.set(tags)

        created_count = 0
        updated_count = 0
        metadata_count = 0

        for position, item in enumerate(rows):

            row_data = item.get("row", {})
            row_index = item.get("row_idx", position)

            file_path = row_data.get("path")

            if not file_path:
                file_path = f"audio_sample_{row_index + 1}.wav"

            file_path = str(file_path)
            title = file_path[:200]

            audio_data = row_data.get("audio")

            if isinstance(audio_data, list):
                audio_info = audio_data[0] if audio_data else {}
            elif isinstance(audio_data, dict):
                audio_info = audio_data
            else:
                audio_info = {}

            audio_url = audio_info.get("src")

            extension = (
                os.path.splitext(file_path)[1]
                .lstrip(".")
                .lower()[:20]
            ) or "audio"

            duration = 0.0
            file_size_mb = 0.0
            sampling_rate = 8000

            if audio_url:

                try:
                    audio_response = requests.get(
                        audio_url,
                        timeout=(10, 60)
                    )
                    audio_response.raise_for_status()

                    audio_content = audio_response.content

                    file_size_mb = round(
                        len(audio_content) / (1024 * 1024),
                        4
                    )

                    actual_rate, actual_duration = read_wav_metadata(
                        audio_content
                    )

                    if actual_rate:
                        sampling_rate = actual_rate

                    if actual_duration is not None:
                        duration = actual_duration
                        metadata_count += 1

                except (
                    requests.RequestException,
                    struct.error,
                    ValueError
                ) as error:

                    self.stdout.write(
                        self.style.WARNING(
                            f"Could not read {title}: {error}"
                        )
                    )

            raw_language = row_data.get("lang_id")
            raw_intent = row_data.get("intent_class")

            language = LANGUAGES.get(
                str(raw_language),
                str(raw_language) if raw_language is not None else ""
            )

            intent = INTENTS.get(
                str(raw_intent),
                str(raw_intent) if raw_intent is not None else ""
            )

            file_url = (
                f"{DATASET_URL}/viewer/all/train?row={row_index}"
            )

            _, created = MediaFile.objects.update_or_create(
                dataset=dataset,
                title=title,
                defaults={
                    "file_url": file_url,
                    "format": extension,
                    "duration": duration,
                    "file_size_mb": file_size_mb,
                    "sampling_rate": sampling_rate,
                    "transcription": (
                        row_data.get("transcription") or ""
                    ),
                    "english_transcription": (
                        row_data.get("english_transcription") or ""
                    ),
                    "intent_class": intent,
                    "language": language,
                }
            )

            if created:
                created_count += 1
            else:
                updated_count += 1

        self.stdout.write(
            self.style.SUCCESS(
                "Minds14 import completed successfully!"
            )
        )

        self.stdout.write(f"Records received: {len(rows)}")
        self.stdout.write(f"New media files: {created_count}")
        self.stdout.write(f"Updated media files: {updated_count}")
        self.stdout.write(
            f"Audio metadata successfully read: {metadata_count}"
        )
