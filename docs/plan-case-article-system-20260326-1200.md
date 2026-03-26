# Plan: German Case-Article Learning System

> Build Phase 1 (gender assignment) of the case-article learning system — noun model, session tracking, trial API, placement test, and web frontend with an audio gender-sort trial. Gamification, SRS, phase progression, and Phases 2-5 are future features (see `docs/roadmap.md`).

## The Trial

The learner hears three nouns spoken in sequence, each with its article. They drag them into three buckets (der / die / das). This forces auditory discrimination of the articles while reinforcing the three-category system. It combines spatial reasoning and grouping for higher engagement than simple tap-the-answer.

## Commits

### Commit 1: Core noun model (`cases` app)

**Files:**
- `backend/cases/__init__.py` — empty init
- `backend/cases/apps.py` — CasesConfig app
- `backend/cases/models.py` — Noun model
- `backend/cases/admin.py` — admin registration
- `backend/cases/migrations/0001_initial.py` — auto-generated
- `backend/config/settings.py` — add `"cases"` to INSTALLED_APPS

**Details:**
- `Noun` model: `word` (CharField), `gender` (CharField choices: M/F/N)
- Admin uses `list_display`, `list_filter`, `search_fields` following `training/admin.py` pattern

**Validates:** `python manage.py makemigrations cases && python manage.py migrate && python manage.py shell -c "from cases.models import Noun; print('OK')"`

---

### Commit 2: Session and answer tracking models

**Files:**
- `backend/cases/models.py` — add `CaseSession`, `Answer` models
- `backend/cases/migrations/0002_session_models.py` — auto-generated

**Details:**
- `CaseSession`: `session_key` (CharField, client-generated UUID stored in localStorage), `trial_count` (IntegerField), `correct_count` (IntegerField), `completed` (BooleanField), `created_at`
- `Answer`: FK CaseSession, FK Noun (nullable), `expected` (CharField, the correct article), `given` (CharField, what the learner chose), `is_correct` (BooleanField), `created_at`

**Validates:** `python manage.py migrate`, shell test creating session + answers

---

### Commit 3: Seed 150 nouns

**Files:**
- `backend/cases/management/__init__.py` — empty
- `backend/cases/management/commands/__init__.py` — empty
- `backend/cases/management/commands/seed_nouns.py` — 150 nouns

**Details:**
- `seed_nouns`: 150 nouns — 60 neuter, 45 masculine, 45 feminine — from top-frequency list with word and gender
- Neuter is over-represented because it's the hardest category for Arabic speakers (no L1 equivalent)
- Uses `get_or_create` pattern from existing `seed_pairs.py`

**Validates:** `python manage.py seed_nouns` — verify 150 nouns in shell (60 N, 45 M, 45 F)

---

### Commit 4: Trial session API (create session, get next trial, submit answers)

**Files:**
- `backend/cases/serializers.py` — CaseSessionSerializer, TrialSerializer, AnswerSerializer
- `backend/cases/views.py` — CaseSessionViewSet with custom actions
- `backend/cases/trial_engine.py` — trial generation and answer evaluation
- `backend/cases/urls.py` — router registration
- `backend/config/urls.py` — add `path("api/cases/", include("cases.urls"))`

**Details:**
- Endpoints:
  - `POST /api/cases/sessions/` — create session, accepts `session_key` in request body
  - `GET /api/cases/sessions/{id}/next/` — get next trial (calls trial_engine)
  - `POST /api/cases/sessions/{id}/answer/` — submit 3 answers (one per noun), record Answers, return feedback
  - `GET /api/cases/sessions/{id}/` — retrieve session with results
- `trial_engine.py`:
  - `select_trial(session_key, session)` — picks 3 nouns (one per gender, or weighted by errors), returns their IDs and audio URLs
  - `evaluate_answers(trial_nouns, user_placements)` — checks each noun's placement against correct gender, returns per-noun feedback
- Response for `/next/` returns: `{ trial_id, nouns: [{ id, word, audio_url }, ...] }` — 3 nouns to be played and sorted
- Response for `/answer/` accepts: `{ placements: [{ noun_id, bucket: "der"|"die"|"das" }, ...] }` — returns per-noun `is_correct` + correct article
- All views are unauthenticated (AllowAny)
- Router uses `DefaultRouter` following `training/urls.py` pattern

**Validates:** Manual API test: create session → get trial → submit 3 placements → verify 3 Answer records created

---

### Commit 5: Onboarding and placement test API

**Files:**
- `backend/cases/views.py` — add `PlacementViewSet`
- `backend/cases/serializers.py` — PlacementSerializer, PlacementResultSerializer
- `backend/cases/placement.py` — placement scoring logic

**Details:**
- `POST /api/cases/placement/` — returns 8 nouns (3 masc, 2 fem, 3 neuter)
- `POST /api/cases/placement/submit/` — accepts `session_key` + 8 answers, scores:
  - 6+ correct with 1+ neuter: accelerated (batch_size=20)
  - 4-5 correct, 0 neuter: standard, extra neuter weighting
  - 0-3 correct: reduced (batch_size=8)
- Returns `{ batch_size: N, neuter_boost: bool }`
- Stores placement result keyed by `session_key`

**Validates:** POST 8 answers, verify correct placement bucket

---

### Commit 6: TTS audio generation for nouns

**Files:**
- `backend/cases/management/commands/generate_case_audio.py` — management command
- `backend/cases/tasks.py` — Celery task for async TTS

**Details:**
- Follow pattern from existing `training/management/commands/generate_audio.py`
- Uses `edge-tts` (already in requirements.txt) for Hochdeutsch audio of each noun with its article (e.g. "der Tisch")
- Saves to `media/audio/cases/`
- Celery task `generate_noun_audio(noun_id)` for async generation

**Validates:** `python manage.py generate_case_audio --limit 5`, verify MP3 files

---

### Commit 7: Web frontend — routing, layout, and API client

**Files:**
- `web/package.json` — add `react-router-dom`
- `web/src/main.tsx` — wrap App in BrowserRouter
- `web/src/App.tsx` — refactor to Router with routes
- `web/src/api/client.ts` — simple fetch wrapper
- `web/src/api/cases.ts` — typed API functions for cases endpoints
- `web/src/types/cases.ts` — TypeScript interfaces matching serializers
- `web/src/hooks/useSessionKey.ts` — hook that generates/reads a UUID from localStorage to identify the learner
- `web/src/components/Layout.tsx` — shell layout with nav
- `web/src/pages/Home.tsx` — landing page
- `web/src/pages/perception/PerceptionTraining.tsx` — moved existing perception logic

**Details:**
- `client.ts`: thin fetch wrapper, appends `session_key` query param to all cases API calls
- `useSessionKey.ts`: generates a UUID on first visit, stores in localStorage, returns it for all API calls
- Routes: `/` (home), `/perception` (existing), `/cases` (entry), `/cases/session`
- Move current `App.tsx` content into `PerceptionTraining.tsx` with minimal changes
- `Layout.tsx`: nav with links to Perception Training and Case Training

**Validates:** `npm run dev`, navigate between `/` and `/perception`, existing training still works

**Risk:** Large refactor of web frontend. Must preserve existing perception training.

---

### Commit 8: Web frontend — placement test flow

**Files:**
- `web/src/pages/cases/Placement.tsx` — placement test
- `web/src/pages/cases/PlacementResult.tsx` — result display
- `web/src/App.tsx` — add placement routes

**Details:**
- Fetches 8 nouns, shows one at a time with der/die/das buttons
- Green flash 200ms correct, red flash + correct answer 1.5s incorrect
- Auto-detect if placement completed (check localStorage flag), redirect if not
- Result shows Arabic "al-" → German der/die/das concept framing

**Validates:** Complete placement flow as new visitor

---

### Commit 9: Web frontend — audio gender-sort trial

**Files:**
- `web/src/pages/cases/TrialSession.tsx` — session controller
- `web/src/components/trial/AudioGenderSort.tsx` — the drag-and-drop trial component
- `web/src/components/trial/TrialFeedback.tsx` — per-noun feedback overlay
- `web/src/components/trial/SessionResults.tsx` — end-of-session results
- `web/src/styles/trial.css` — trial styles

**Details:**
- `TrialSession.tsx`: state machine (loading → trial → feedback → next/results), calls `GET .../next/` for 3 nouns, `POST .../answer/` to submit placements
- `AudioGenderSort.tsx`:
  - Three nouns are played in sequence via `Audio` API (auto-play one after another with brief pause)
  - Each noun appears as a draggable card showing the word text after its audio plays
  - Three drop zones / buckets labeled "der", "die", "das" at the bottom
  - Learner drags each noun card into the bucket they think is correct
  - A "replay" button lets the learner hear any individual noun again
  - Submit button enabled only when all 3 nouns are placed
- `TrialFeedback.tsx`: after submission, each noun card shows green (correct) or red (incorrect with correct article displayed) for 1.5s
- `SessionResults.tsx`: end-of-session summary — total correct/total, list of missed nouns with correct articles

**Validates:** Start session, hear 3 nouns, drag into buckets, submit, verify feedback and answers recorded

---

### Commit 10: Error pattern detection

**Files:**
- `backend/cases/error_analysis.py` — error pattern detection
- `backend/cases/tests/__init__.py` — empty (if not already created)
- `backend/cases/tests/test_error_analysis.py` — tests
- `backend/cases/views.py` — integrate into answer endpoint

**Details:**
- `detect_error_patterns(session_key)`: analyzes Answer records to detect NEUTER_AS_MASCULINE (>40%), FEMININE_DEFAULT (using "die" for everything >50%)
- `get_intervention(session_key, noun)`: returns hint if 3+ consecutive errors on same noun
- Integrated into answer endpoint — response includes `error_pattern` and `hint` fields when detected
- Error classification: GENDER_ERROR with sub-type

**Validates:** `python manage.py test cases.tests.test_error_analysis`

---

### Commit 11: Trial selection with error-weighted randomization

**Files:**
- `backend/cases/trial_engine.py` — expand selection algorithm
- `backend/cases/tests/test_trial_engine.py` — tests

**Details:**
- Each trial picks 3 nouns — one per gender by default, ensuring all three buckets are exercised
- Noun selection weighted by error history: nouns with more wrong answers appear more often
- Neuter over-representation: when not constrained to one-per-gender, ~40% of selected nouns are neuter
- Batch progression: new batch of nouns unlocks only after current batch reaches 75% accuracy across 2 consecutive sessions
- Avoids repeating the same nouns across consecutive trials within a session

**Validates:** `python manage.py test cases.tests.test_trial_engine`

---

## Execution Strategy

**Dependency graph:**
- Commit 1 → Commit 2 (needs Noun model)
- Commit 2 → Commits 3, 4 (needs session/answer models)
- Commit 4 → Commits 5, 10, 11 (needs trial API)
- Commit 1 → Commit 6 (needs Noun for audio)
- Commit 7 → Commits 8, 9 (all frontend needs routing)

**Execution waves:**

### Wave 1
- Commit 1 — Core noun model

### Wave 2
- Commit 2 — Session + answer models

### Wave 3 (parallel, no worktree)
| Commit | Summary | Files |
|--------|---------|-------|
| 3 | Seed 150 nouns | `backend/cases/management/commands/seed_nouns.py` |
| 4 | Trial session API | `backend/cases/views.py`, serializers, trial_engine, urls |
| 6 | TTS audio generation | `backend/cases/management/commands/generate_case_audio.py` |
| 7 | Web routing + API client | `web/src/**` (new files + App.tsx refactor) |

### Wave 4 (parallel, no worktree)
| Commit | Summary | Files |
|--------|---------|-------|
| 5 | Placement API | `backend/cases/views.py`, placement.py |
| 8 | Web placement flow | `web/src/pages/cases/Placement.tsx` |
| 10 | Error analysis backend | `backend/cases/error_analysis.py` |
| 11 | Trial selection algorithm | `backend/cases/trial_engine.py` |

### Wave 5
| Commit | Summary | Files |
|--------|---------|-------|
| 9 | Web audio gender-sort trial | `web/src/components/trial/*.tsx` |
