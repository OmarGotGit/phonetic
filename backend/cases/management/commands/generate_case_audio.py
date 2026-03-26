from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from cases.models import Noun
from tts.ipa import NOUN_IPA
from tts.ssml import build_word_ssml
from tts.synthesizer import synthesize_to_file


class Command(BaseCommand):
    help = "Generate article+noun audio files for case training via Azure TTS."

    def add_arguments(self, parser):
        parser.add_argument(
            "--force", action="store_true",
            help="Regenerate all audio files, even if they already exist.",
        )
        parser.add_argument(
            "--limit", type=int, default=0,
            help="Generate only the first N missing files.",
        )
        parser.add_argument(
            "--voice", type=str, default="de-DE-FlorianMultilingualNeural",
            help="Azure TTS voice name (default: de-DE-FlorianMultilingualNeural).",
        )

    def handle(self, *args, **options):
        force = options["force"]
        limit = options["limit"]
        voice = options["voice"]

        output_dir = Path(settings.MEDIA_ROOT) / "audio" / "cases"
        output_dir.mkdir(parents=True, exist_ok=True)

        nouns = Noun.objects.all()
        generated = 0
        skipped = 0

        for noun in nouns:
            output_path = output_dir / f"{noun.word.lower()}.mp3"

            if output_path.exists() and not force:
                skipped += 1
                continue

            ipa = NOUN_IPA.get(noun.word)
            ssml = build_word_ssml(noun.word, voice=voice, ipa=ipa)
            synthesize_to_file(ssml, output_path)
            generated += 1
            self.stdout.write(f"  Generated: {noun.word}")

            if limit and generated >= limit:
                break

        self.stdout.write(self.style.SUCCESS(
            f"Done. Generated {generated}, skipped {skipped}."
        ))
