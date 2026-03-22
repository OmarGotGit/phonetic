from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import FileResponse
import tempfile
import os
import traceback

from backend.wordbank.words import get_random_word, get_word, _WORDS
from backend.audio.tts import _generate as _generate_tts
from backend.api.schemas import WordResponse, PracticeResponse

router = APIRouter(prefix="/api")


def _word_entry_to_response(entry) -> WordResponse:
    return WordResponse(
        german=entry.german,
        ipa=entry.ipa,
        difficulty=entry.difficulty,
        target_phonemes=list(entry.target_phonemes),
        translation=entry.translation,
    )


@router.get("/words", response_model=list[WordResponse])
async def list_words(difficulty: int | None = None):
    """Return all words, optionally filtered by difficulty."""
    words = _WORDS
    if difficulty is not None:
        words = [w for w in words if w.difficulty == difficulty]
    return [_word_entry_to_response(w) for w in words]


@router.get("/words/random", response_model=WordResponse)
async def random_word(difficulty: int | None = None):
    """Return a random word, optionally filtered by difficulty."""
    entry = get_random_word(difficulty=difficulty)
    return _word_entry_to_response(entry)


@router.get("/audio/reference/{word}")
async def reference_audio(word: str):
    """Generate and return reference TTS audio for a word."""
    try:
        audio_path = await _generate_tts(word)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"TTS generation failed: {e}")
    return FileResponse(audio_path, media_type="audio/mpeg")


@router.post("/practice", response_model=PracticeResponse)
async def practice(word: str = Form(...), audio: UploadFile = File(...)):
    """Analyze user pronunciation of a word."""
    tmp_path = None
    from backend.pipeline import analyze_pronunciation

    try:
        # Save uploaded audio to a temp file
        suffix = os.path.splitext(audio.filename or ".wav")[1]
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp_path = tmp.name
            content = await audio.read()
            tmp.write(content)

        result = analyze_pronunciation(word, tmp_path)
        return PracticeResponse(**result)
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Analysis failed: {e}")
    finally:
        if tmp_path and os.path.exists(tmp_path):
            os.unlink(tmp_path)
