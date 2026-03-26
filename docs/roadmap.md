# Roadmap

## Technical Debt

- **Add DB index to `session_key`** — `CaseSession.session_key` has no database index. Every `detect_error_patterns`, `get_intervention`, and `select_trial` call filters on this column via a JOIN. Add `db_index=True` (or `unique=True`) and generate a migration.
- **`AudioGenderSort` has no audio playback** — The component is named for an audio-first exercise but contains only drag-and-drop sorting with no audio logic. Either add audio playback or rename the component to match its actual behavior.
- **Clean up `setTimeout` in `TrialSession`** — The `setTimeout` callback that advances to the next trial can fire after the component unmounts (e.g. if the user navigates away), triggering a wasted network call and stale state updates. Add an `AbortController` or mounted-flag ref for cleanup.
- **Double queryset evaluation in `get_intervention`** — `len()` on a sliced queryset issues a SQL query without caching results; the subsequent `all(...)` iteration issues a second query. Wrap the sliced queryset in `list()` at assignment time.

## Future Features

### Phase 2: Nominative-Only Immersion
Exercise types:
- **E5 Sentence Completion** — sentence with blank for nominative article, three buttons, case label displayed (offloading principle), TTS on correct
- **E6 Subject Identification** — tap the subject in a complete sentence, "Subjekt → Nominativ" label
- **E7 Article Recall (Production)** — typed input "d__", no buttons, autocomplete disabled, contrastive feedback on error
- **E8 Listening Comprehension** — audio playback, pick matching written sentence from three options differing only in article

Entry criteria: Phase 1 gender accuracy 80%+ across last 100 reviews, neuter accuracy 70%+, 100+ nouns active.

### Phase 3: Accusative as First Case Contrast
Exercise types:
- **E9 Spot the Change** — two stacked sentences (nom vs acc), binary "changed"/"no change" for masculine der→den shift
- **E10 Case Slot Selection** — sentence with blank + persistent verb-case label (e.g. "kaufen → AKKUSATIV"), three accusative buttons
- **E11 Nominative vs. Accusative Sort** — sentence with two highlighted noun phrases, assign Nominativ/Akkusativ to each
- **E12 Verb-Case Association Drill** — verb displayed, select which case it governs
- **E13 Production Fill-in** — typed accusative article given base-form noun in parentheses

Entry criteria: Phase 2 nominative accuracy 85%+, production accuracy 75%+, subject identification 80%+.

### Phase 4: Dative
Exercise types:
- **E13 Concept Introduction (Lesson)** — animated giving/receiving scenario with three labeled roles, Arabic RTL panel, "I understand" button
- **E14 Preposition-Case Matching** — dative preposition + noun, select correct dative article (dem/der/dem)
- **E15 Motion vs. Location (Wechselpräpositionen)** — split-screen motion/static animations, select accusative (motion) or dative (static) article
- **E16 Three-Case Sentence Builder** — multi-blank sentence, case labels above each blank, fill sequentially left to right
- **E17 Dative Production** — typed full prepositional phrase (e.g. "bei der Arbeit")

Entry criteria: Phase 3 accusative accuracy 85%+, accusative masculine production 80%+, nom vs acc discrimination 85%+, 70% of items at 3+ day SRS intervals.

### Phase 5: Genitive
Exercise types:
- **E18 Reading Recognition** — short text with underlined genitive constructions, select meaning from two options
- **E19 Genitive vs. Dative Distinction** — preposition accepting both genitive (formal) and dative (colloquial), select form, shown both as acceptable with register labels
- **E20 Possession Construction** — given two nouns, construct genitive phrase, select article + confirm -s/-es suffix
- **E21 Four-Case Review** — sentence with tappable noun phrases, assign case from four options (capstone exercise)

Entry criteria: Phase 4 dative accuracy 80%+, dative production 75%+, three-case mixed review 80%+, 60% of dative items at 4+ day SRS intervals.

### FSRS Spaced Repetition System
Full FSRS-5 spaced repetition engine for intelligent review scheduling:
- Pure Python FSRS-5 implementation with `FSRSCard` and `ReviewLog` dataclasses
- Core `schedule(card, rating, now)` function computing optimal review intervals
- L1-specific difficulty weighting: dative items start at stability 0.3, neuter/nominative at 0.5, genitive at 0.7, masculine/feminine nominative at 1.0
- Production exercises receive 1.5x interval multiplier over recognition exercises
- `SRSCard` Django model tracking per-noun, per-case, per-exercise-type review state
- `ReviewLog` model for full review history
- Manager method `due_for_review()` for selecting cards past their due date
- SRS-weighted exercise selection: due cards prioritized, new cards introduced when nothing is due
- Cross-phase review mixing: Phase 2+ mixes 20% review items from previous phases
- Dative floor: 40% dative items in Phase 4 mixed reviews

### Phase Progression and Gate-Checking
Automated phase transition system with accuracy, retention, and production gates:
- `Phase` model: `number` (1-5), `name`, `description`, `accuracy_gate`, `retention_gate_days`, `retention_gate_pct`, `production_ratio_gate`
- Gate checks: `check_accuracy_gate()` (last 100 answers vs threshold), `check_production_ratio()`, `check_neuter_accuracy()` (Phase 1→2 specific)
- `check_phase_transition(session_key) -> int | None` — returns next phase if all gates pass
- Regression handling: `check_regression()` detects <65% and <50% accuracy drops on previously mastered phases, triggers review sessions
- PRD thresholds: 80%/85%/85%/80% accuracy gates; 0/30/35/40% production ratios per phase

### Exercise Content Models
Structured content for Phases 2-5:
- `SentenceTemplate`: template with blank, full_sentence, target_noun FK, target_case, target_article, phase FK, audio, exercise_types
- `Verb`: infinitive, case_governance (ACC/DAT/ACC_DAT), phase_introduced, example_sentence
- `Preposition`: word, case_governance (DAT/ACC/GEN/WECHSEL), is_wechsel flag
- Seed data: 50 nominative templates (Phase 2), 80 accusative (Phase 3), dative (Phase 4), genitive passages (Phase 5); 25 accusative verbs, 15 dative verbs; 8 dative prepositions, 9 Wechselpräpositionen, genitive prepositions

### Phase 2-5 Web Frontend Exercise Components
- Phase 2: SentenceCompletion, SubjectIdentification, ArticleRecall, ListeningComprehension
- Phase 3: SpotTheChange, CaseSlotSelection, NomAccSort, VerbCaseAssociation, ProductionFillin
- Phase 4: ConceptLesson, PrepositionCaseMatch, MotionVsLocation, ThreeCaseSentenceBuilder, DativeProduction
- Phase 5: ReadingRecognition, GenitiveDativeDistinction, PossessionConstruction, FourCaseReview

### Advanced Gamification (Phases 2-5)
Badges and challenges beyond Phase 1:
- "Masculine Shift" badge — accusative der→den mastery (Phase 3)
- "Dative Navigator" badge — dative preposition mastery (Phase 4)
- "Complete System" achievement — four-case mixed review 80%+ (Phase 5)
- "Case Detective" weekly challenge — identify nom/acc nouns in 10 sentences (Phase 3)
- "Dative Conqueror" multi-week progress arc with visual cityscape (Phase 4)
- "Wechsel Challenge" daily mini-challenge for motion vs location (Phase 4)
- Reading challenges with "Real German" badges (Phase 5)
- Mentorship unlock for Phase 5 completers
- Learning path vertical journey visualization across all 5 phases

### Error Pattern Detection (Phases 2-5)
Extended error analysis beyond gender errors:
- CASE_DIRECTION_CONFUSION: nominative used in accusative slots >30%
- DATIVE_AVOIDANCE: dative accuracy significantly lower than accusative after 2 weeks
- FORM_OVERLAP_CONFUSION: dative feminine "der" confused with nominative masculine "der"
- Per-phase regression detection with <65% and <50% thresholds
- Mini-lesson interventions triggered by 3+ consecutive errors on same item

### User Authentication
JWT-based authentication with `djangorestframework-simplejwt`:
- `LearnerProfile` model (OneToOne to User) with native_language, current_phase, onboarding status
- Per-user progress persistence across devices
- Protected API endpoints
- Web frontend login/register pages with `ProtectedRoute` guard
