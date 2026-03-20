# Phonetic — German Pronunciation Trainer for Arabic Speakers

## Project Overview

CLI app that helps Egyptian Arabic speakers improve German pronunciation through scientific phonetic analysis. The user says a German word, the app analyzes their pronunciation at the phoneme level, and gives feedback in Arabic explaining what was wrong and how to fix it.

**Target user:** B2-level German speaker, native Egyptian Arabic, free practice mode.
**Trajectory:** CLI prototype (stateless, single-word) → mobile app with persistence and SRS.

## Architecture

### Pipeline

```
Input word → phonemizer (text→IPA) → edge-tts (reference audio)
                                          ↓
User microphone → Whisper+WhisperX (STT+alignment) → wav2vec2-phoneme (audio→IPA)
                                                          ↓
                                        Compare predicted IPA vs reference IPA
                                                          ↓
                                        Parselmouth (formant analysis for vowels)
                                                          ↓
                                        Arabic feedback with articulatory tips
```

### Feedback language

All user-facing text is in MSA Arabic (فصحى). MSA was chosen over Egyptian dialect because the phonetic/articulatory terminology is standardized in MSA and understood by all Arabic speakers.

## Stack

| Package | Purpose |
|---|---|
| `openai-whisper` + `whisperx` | Speech-to-text with word-level alignment |
| `transformers` (wav2vec2) | Phoneme-level IPA extraction |
| `parselmouth` | Formant analysis (F1/F2/F3) for vowel quality |
| `librosa` | Audio loading, spectrograms |
| `edge-tts` | Reference pronunciation generation |
| `phonemizer` | German text → IPA transcription (espeak-ng backend) |
| `py-fsrs` | Spaced repetition (future, when persistence is added) |
| `sounddevice` / `soundfile` | Microphone recording and audio I/O |

## Commands

```bash
# Install dependencies
pip install -r requirements.txt

# espeak-ng must be installed separately (phonemizer backend)
# Windows: download from https://github.com/espeak-ng/espeak-ng/releases
# Linux: sudo apt install espeak-ng

# Run the app
python phonetic.py

# Run with a specific word
python phonetic.py --word "Übung"

# Run tests
pytest tests/
```

## Lessons Learned

<!-- Add entries here as we discover things during development -->
<!-- Format: **YYYY-MM-DD: Short title** — description of what we learned -->
