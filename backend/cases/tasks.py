import asyncio
from pathlib import Path

import edge_tts
from celery import shared_task
from django.conf import settings

VOICE = "de-DE-ConradNeural"
OUTPUT_DIR = Path(settings.MEDIA_ROOT) / "audio" / "cases"


@shared_task
def generate_noun_audio(noun_id):
    """Generate TTS audio for a single noun."""
    from cases.models import Noun

    noun = Noun.objects.get(pk=noun_id)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / f"{noun.id}.mp3"
    if output_path.exists():
        return f"Already exists: {output_path}"

    text = f"{noun.get_article()} {noun.word}"
    communicate = edge_tts.Communicate(text, VOICE)
    asyncio.run(communicate.save(str(output_path)))
    return f"Generated: {text} -> {output_path}"
