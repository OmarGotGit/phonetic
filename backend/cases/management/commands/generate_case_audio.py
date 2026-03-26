import asyncio
from pathlib import Path

import edge_tts
from django.conf import settings
from django.core.management.base import BaseCommand

from cases.models import Noun

VOICE = "de-DE-ConradNeural"
OUTPUT_DIR = Path(settings.MEDIA_ROOT) / "audio" / "cases"


async def generate_audio(text, output_path):
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(str(output_path))


class Command(BaseCommand):
    help = "Generate TTS audio for nouns (article + word, e.g. 'der Tisch')."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limit",
            type=int,
            default=0,
            help="Limit the number of nouns to process (0 = all).",
        )

    def handle(self, *args, **options):
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        nouns = Noun.objects.all()
        limit = options["limit"]
        if limit:
            nouns = nouns[:limit]

        created = 0
        for noun in nouns:
            filename = f"{noun.id}.mp3"
            output_path = OUTPUT_DIR / filename
            if output_path.exists():
                continue

            text = f"{noun.get_article()} {noun.word}"
            self.stdout.write(f"  Generating: {text}")
            asyncio.run(generate_audio(text, output_path))
            created += 1

        self.stdout.write(self.style.SUCCESS(
            f"Generated {created} audio files in {OUTPUT_DIR}."
        ))
