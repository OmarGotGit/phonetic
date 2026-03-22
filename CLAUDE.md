# Phonetic — German Pronunciation Trainer for Arabic Speakers

## Project Overview

App that helps Egyptian Arabic speakers improve German pronunciation through scientific phonetic analysis. The user says a German word, the app analyzes their pronunciation at the phoneme level, and gives feedback explaining what was wrong and how to fix it.

- **Backend:** Python (FastAPI) — phonetic analysis pipeline
- **Mobile:** React Native (Expo) — user-facing app
- **Web:** React (Vite) — browser version

**Target user:** B2-level German speaker, native Egyptian Arabic, free practice mode.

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

## Commands

```bash
# Start backend API + web dev server (from root)
npm run dev

# Start backend API + Expo dev server (from mobile/)
cd mobile && npm run dev

# Run tests
pytest tests/
```

## Lessons Learned

- **wav2vec2 CTC is unreliable for German phoneme assessment.** Free CTC decoding outputs wrong phonemes; reference-guided scoring gives 0% because blank tokens dominate ~90% of frames; key phonemes like `ʏ` aren't in the model vocabulary. Replaced with Whisper-IPA + Formant hybrid: Whisper transcribes → phonemizer converts to IPA → edit-distance comparison, with Parselmouth formant analysis catching vowel quality errors that Whisper hides.
- **`phoneme_extractor.py` is kept but not imported.** It may be useful for future experiments but is not part of the active pipeline.

<!-- Add entries here as we discover things during development -->
<!-- Format: **YYYY-MM-DD: Short title** — description of what we learned -->
