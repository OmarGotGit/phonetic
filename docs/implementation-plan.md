# Phonetic — Implementation Plan

## Context

Building a CLI prototype that helps an Egyptian Arabic speaker (B2 German) improve German pronunciation. The app records a word, extracts phonemes via ML, compares against reference IPA, and gives Arabic feedback with articulatory tips. This plan is structured for parallel execution across isolated worktrees.

## Project Structure

```
phonetic/
├── CLAUDE.md
├── requirements.txt
├── phonetic.py                    # CLI entry point
├── src/
│   ├── __init__.py
│   ├── config.py                  # Constants, model names, audio settings
│   ├── audio/
│   │   ├── __init__.py
│   │   ├── tts.py                 # edge-tts reference audio
│   │   ├── recorder.py            # sounddevice mic recording
│   │   └── playback.py            # audio playback
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── transcriber.py         # Whisper + WhisperX STT
│   │   ├── phoneme_extractor.py   # wav2vec2 IPA extraction
│   │   ├── reference_ipa.py       # phonemizer text→IPA
│   │   ├── comparator.py          # Weighted edit-distance IPA comparison
│   │   └── formant_analyzer.py    # Parselmouth F1/F2 vowel analysis
│   ├── feedback/
│   │   ├── __init__.py
│   │   ├── generator.py           # Arabic feedback from comparison results
│   │   └── contrastive_db.py      # Egyptian Arabic ↔ German phoneme database
│   └── wordbank/
│       ├── __init__.py
│       └── words.py               # Built-in word list with metadata
├── src/pipeline.py                # Orchestrates full single-word flow
└── tests/
    ├── __init__.py
    ├── conftest.py
    ├── test_reference_ipa.py
    ├── test_comparator.py
    ├── test_contrastive_db.py
    ├── test_feedback_generator.py
    ├── test_formant_analyzer.py
    └── test_wordbank.py
```

## Parallel Tracks

The dependency graph allows 3 independent worktrees that can run simultaneously, plus a final integration step.

```
Track A (Linguistics)     Track B (Audio I/O)      Track C (ML Inference)
─────────────────────     ──────────────────────    ──────────────────────
config.py (shared)        config.py (shared)        config.py (shared)
contrastive_db.py         tts.py                    transcriber.py
words.py                  playback.py               phoneme_extractor.py
reference_ipa.py          recorder.py               formant_analyzer.py
comparator.py
generator.py
        │                        │                         │
        └────────────────────────┼─────────────────────────┘
                                 │
                         Track D (Integration)
                         ────────────────────
                         pipeline.py
                         phonetic.py
                         requirements.txt
                         all tests
```

---

## Track A — Linguistics & Scoring (no ML, no hardware)

Zero external dependencies beyond `phonemizer`/`espeak-ng`. Pure data and algorithms.

### A1. `src/config.py`
Shared constants. Each track creates what it needs; merge at integration.
- `SAMPLE_RATE = 16000`, `CHANNELS = 1`, `MAX_RECORDING_SECONDS = 5`
- `SILENCE_THRESHOLD = 0.01`, `SILENCE_DURATION = 1.5`
- `WHISPER_MODEL = "medium"`, `WAV2VEC2_PHONEME_MODEL = "facebook/wav2vec2-lv-60-espeak-cv-ft"`
- `TTS_VOICE = "de-DE-ConradNeural"`, `TTS_RATE = "-20%"`
- `TEMP_DIR` under system temp
- `PHONEMIZER_LANGUAGE = "de"`, `PHONEMIZER_BACKEND = "espeak"`

### A2. `src/feedback/contrastive_db.py`
Frozen dataclass `PhonemeEntry` with fields: `ipa`, `german_grapheme`, `tier`, `typical_substitution`, `arabic_name`, `articulation_tip` (MSA), `example_words`, `category` (vowel/consonant/diphthong/cluster), `f1_range`, `f2_range`.

Database entries (adjusted for Egyptian Arabic — no /ɡ/ entry):
- **Tier 1:** yː, ʏ, øː, œ, ç, p, ɔʏ (7 entries)
- **Tier 2:** pʰ, tʰ, kʰ, ə, v (5 entries)
- **Tier 3:** x, ʁ, aɪ, aʊ (4 entries)

Each entry has MSA Arabic articulatory tip. For vowels, include F1/F2 expected ranges (Hz) from Sendlmeier & Seebode 2006.

Functions: `lookup(ipa) -> PhonemeEntry | None` (exact then fuzzy substring match), `get_all_problematic_phonemes() -> list[str]`.

### A3. `src/wordbank/words.py`
Frozen dataclass `WordEntry`: `german`, `ipa`, `difficulty` (1-3), `target_phonemes` (list of IPA keys into contrastive DB), `translation_ar`.

~28 words balanced across tiers. Functions: `get_random_word(difficulty=None)`, `get_word(german)`.

### A4. `src/analysis/reference_ipa.py`
- `text_to_ipa(word: str) -> str` — calls `phonemize()` with `language="de"`, `backend="espeak"`, `with_stress=True`
- `ipa_to_phoneme_list(ipa: str) -> list[str]` — tokenizer that handles:
  - Multi-char: affricates `t͡s, t͡ʃ, p͡f`, diphthongs `aɪ, aʊ, ɔʏ`
  - Length mark `ː` attaches to preceding vowel
  - Strips stress marks `ˈ ˌ` and syllable boundaries

### A5. `src/analysis/comparator.py` — Core algorithm
**Similarity matrix** `_SIMILAR_PAIRS: dict[tuple[str,str], float]` — maps phoneme pairs to substitution cost (0.0=identical, 1.0=unrelated). Key pairs:
- Rounded↔unrounded: (yː,iː)=0.3, (ʏ,ɪ)=0.3, (øː,eː)=0.3, (œ,ɛ)=0.3
- Length only: (yː,ʏ)=0.2, (iː,ɪ)=0.2, etc.
- Voicing: (p,b)=0.3, (t,d)=0.3
- Fricative confusion: (ç,ʃ)=0.4, (ç,x)=0.4, (v,f)=0.3

**Weighted edit-distance alignment** `_align_phonemes(ref, pred)`:
- DP with custom costs: sub=matrix lookup, insertion=0.8, deletion=0.9
- Returns `list[tuple[str|None, str|None]]` alignment pairs

**Compare function** `compare(reference_ipa, predicted_ipa) -> ComparisonResult`:
- Tokenize both IPA strings
- Align
- Walk alignment, classify errors (substitution/deletion/insertion)
- Cross-reference each error against contrastive DB
- Flag `is_expected_substitution` when error matches known Egyptian Arabic pattern
- Score = mean of per-phoneme scores (1.0 - cost)

Dataclasses: `PhonemeError` (position, reference, predicted, error_type, db_entry, is_expected_substitution), `ComparisonResult` (reference_ipa, predicted_ipa, alignment, errors, score, phoneme_scores).

### A6. `src/feedback/generator.py`
- `generate_feedback(comparison, formant_results=None, word="") -> str`
- Builds multi-line Arabic output:
  - Score header with emoji (🟢≥90%, 🟡≥70%, 🔴<70%)
  - IPA comparison (reference vs predicted)
  - Per-error: type label in Arabic, articulatory tip from DB, expected-substitution flag
  - Formant diagnosis in Arabic if available (unrounded/too_open/too_close/too_front/too_back)
  - Encouragement line

---

## Track B — Audio I/O (no ML)

Only depends on `edge-tts`, `sounddevice`, `soundfile`, `librosa`. Can be developed/tested with any audio file.

### B1. `src/audio/tts.py`
- `generate_reference_audio(word: str) -> str` — async edge-tts call, saves MP3 to TEMP_DIR, returns path
- Uses `edge_tts.Communicate(word, TTS_VOICE, rate=TTS_RATE)`

### B2. `src/audio/playback.py`
- `play_audio(path: str) -> None` — loads via librosa, plays via `sd.play()`, waits

### B3. `src/audio/recorder.py`
- `record_user(prompt_text="") -> str` — streams from mic via `sd.InputStream` callback
- Auto-stops on silence (amplitude < `SILENCE_THRESHOLD` for `SILENCE_DURATION` seconds) or max duration
- Saves WAV to TEMP_DIR, returns path

---

## Track C — ML Inference (requires GPU)

Heavy dependencies: `torch`, `transformers`, `whisper`, `whisperx`, `parselmouth`.

### C1. `src/analysis/transcriber.py`
- Lazy-loads Whisper model (`medium`, CUDA)
- `transcribe_and_align(audio_path) -> dict` with keys: `text`, `language`, `word_segments` (list of `{word, start, end}`)
- Uses WhisperX for word-level alignment; falls back to full audio duration if alignment fails on single words

### C2. `src/analysis/phoneme_extractor.py`
- Lazy-loads `wav2vec2-lv-60-espeak-cv-ft` (CUDA)
- `extract_phonemes(audio_path) -> str` — returns IPA string
- `extract_phonemes_with_timestamps(audio_path) -> list[dict]` — returns `[{phoneme, start, end}]` using CTC frame decoding (frame = 320/16000 = 20ms)

### C3. `src/analysis/formant_analyzer.py`
- `analyze_vowel_formants(audio_path, start_time, end_time, phoneme_ipa) -> FormantResult | None`
- Uses Parselmouth: extract segment, `To Formant (burg)`, measure F1/F2 at temporal midpoint
- Compares against `f1_range`/`f2_range` from contrastive DB
- Diagnosis logic: for rounded vowels (yː, ʏ, øː, œ), F2 too high = "unrounded" (most common Egyptian Arabic error); otherwise too_open/too_close/too_front/too_back based on F1/F2 deviation direction
- Dataclass `FormantResult`: phoneme, f1/f2 measured, f1/f2 expected, f1_ok, f2_ok, diagnosis

---

## Track D — Integration (after A+B+C merge)

### D1. `src/pipeline.py`
Wires everything together in `run_single_word(word: str) -> str`:
1. `text_to_ipa(word)` → reference IPA
2. `generate_reference_audio(word)` → play via `play_audio()`
3. `record_user()` → user WAV
4. `transcribe_and_align()` → verify word recognized
5. `extract_phonemes()` → predicted IPA
6. `compare(reference_ipa, predicted_ipa)` → ComparisonResult
7. For vowel errors: `extract_phonemes_with_timestamps()` + `analyze_vowel_formants()` → FormantResults
8. `generate_feedback(result, formant_results, word)` → print Arabic feedback

### D2. `phonetic.py`
CLI entry point with argparse:
- `--word/-w` — specific word to practice
- `--difficulty/-d` — tier filter for random words (1/2/3)
- `--loop/-l` — keep practicing in a loop
- Arabic banner, loop with "Enter for next / خروج to quit"

### D3. `requirements.txt`
```
openai-whisper>=20231117
whisperx @ git+https://github.com/m-bain/whisperX.git
transformers>=4.36.0
torch>=2.1.0
parselmouth>=0.4.3
librosa>=0.10.1
edge-tts>=6.1.9
phonemizer>=3.2.1
sounddevice>=0.4.6
soundfile>=0.12.1
numpy>=1.24.0
pytest>=7.4.0
```

### D4. Tests
All in `tests/`. Pure-logic tests (no GPU):
- `test_reference_ipa.py` — `text_to_ipa` known words, `ipa_to_phoneme_list` edge cases (diphthongs, affricates, stress)
- `test_comparator.py` — perfect match (score=1.0), known substitution (øː→eː, is_expected=True), deletion (p missing), insertion (extra ə), similarity matrix ordering
- `test_contrastive_db.py` — lookup exact/fuzzy, all entries have non-empty Arabic fields, all tier 1 phonemes present
- `test_feedback_generator.py` — mock ComparisonResult, verify Arabic output, emoji thresholds
- `test_formant_analyzer.py` — mock Parselmouth, test diagnosis logic (unrounded when F2 high for rounded vowel)
- `test_wordbank.py` — random filtering, lookup by name

`conftest.py`: fixtures for sample ComparisonResult (perfect and with errors).

## Verification

1. **Unit tests:** `pytest tests/` — all pure-logic tests pass without GPU/mic
2. **TTS test:** `python -c "from src.audio.tts import generate_reference_audio; print(generate_reference_audio('schön'))"` — produces MP3
3. **Phonemizer test:** `python -c "from src.analysis.reference_ipa import text_to_ipa; print(text_to_ipa('Übung'))"` — outputs IPA containing `yː`
4. **End-to-end:** `python phonetic.py --word Übung` — full pipeline with mic input and Arabic feedback
5. **Loop mode:** `python phonetic.py --loop -d 1` — cycles through tier 1 words

## Known Risks

- **wav2vec2 IPA vs phonemizer IPA may differ in diacritics** — mitigated by similarity matrix and fuzzy lookup; may need a normalization pass
- **WhisperX may struggle with single-word utterances** — fallback to full audio duration if no word segments returned
- **edge-tts outputs MP3** — librosa handles this via ffmpeg (must be installed)
- **Consonant cluster detection** is Tier 1 but is a sequence, not a single phoneme — handle in a follow-up pass in comparator
