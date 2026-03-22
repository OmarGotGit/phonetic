"""Orchestrates the full single-word pronunciation practice flow.

Uses a Whisper-IPA + Formant hybrid approach:
1. Reference IPA from phonemizer (text → IPA)
2. Whisper transcribes user audio → text_to_ipa → predicted IPA
3. Edit-distance comparison catches word/phoneme-level errors
4. Formant analysis catches vowel quality errors that Whisper hides
   (e.g., unrounded /iː/ that Whisper "corrects" to ü)
5. Score fusion merges IPA comparison with formant diagnoses
"""

from __future__ import annotations

from backend.analysis.reference_ipa import text_to_ipa, ipa_to_phoneme_list
from backend.audio.tts import generate_reference_audio
from backend.audio.playback import play_audio
from backend.audio.recorder import record_user
from backend.analysis.transcriber import transcribe_and_align, estimate_phoneme_times, phoneme_weight
from backend.analysis.comparator import compare, ComparisonResult, PhonemeError
from backend.analysis.formant_analyzer import analyze_vowel_formants, FormantResult
from backend.analysis.consonant_analyzer import analyze_consonant, ConsonantResult
from backend.feedback.generator import generate_feedback, generate_feedback_data
from backend.feedback.contrastive_db import lookup

# Rounded front vowels that Whisper systematically masks — it outputs the
# correct German word even when the speaker unrounds or substitutes these.
# For these phonemes, formant analysis is the authoritative signal.
_WHISPER_MASKED_VOWELS = {"yː", "ʏ", "øː", "œ"}


def run_single_word(word: str, debug: bool = False) -> str:
    """Run the full pronunciation practice pipeline for a single German word.

    Args:
        word: The German word to practise.
        debug: Show extra diagnostic output.

    Returns:
        The generated feedback string.
    """
    # 1. Reference IPA
    reference_ipa = text_to_ipa(word)
    ref_phonemes = ipa_to_phoneme_list(reference_ipa)
    print(f"\nReferenz-IPA: /{reference_ipa}/  ({ref_phonemes})")

    # 2. TTS reference audio
    ref_audio_path = generate_reference_audio(word)
    print("Referenzaussprache wird abgespielt...")
    play_audio(ref_audio_path)

    # 3. Record user
    user_audio_path = record_user(prompt_text=f"Sprich das Wort: {word}", debug=debug)

    # 4. Whisper transcription → IPA
    transcript = transcribe_and_align(user_audio_path, prompt=word)
    recognised_text = transcript.get("text", "").strip()
    print(f"Erkannt: {recognised_text}")

    predicted_ipa = text_to_ipa(recognised_text) if recognised_text else ""

    if debug:
        print(f"\n[DEBUG] Referenz-IPA:  /{reference_ipa}/")
        print(f"[DEBUG] Vorhergesagt:  /{predicted_ipa}/")

    # 5. IPA comparison (edit-distance alignment)
    comparison = compare(reference_ipa, predicted_ipa)

    # 6. Estimate phoneme times from word-level alignment
    word_segments = transcript.get("word_segments", [])
    if word_segments:
        word_start = word_segments[0]["start"]
        word_end = word_segments[-1]["end"]
    else:
        word_start, word_end = 0.0, 1.0

    phoneme_times = estimate_phoneme_times(ref_phonemes, word_start, word_end)
    word_duration = word_end - word_start

    # Compute weight ratios for duration analysis
    weights = [phoneme_weight(ph) for ph in ref_phonemes]
    total_weight = sum(weights) or 1.0

    if debug:
        print("\n[DEBUG] Geschätzte Phonemzeiten:")
        for pt in phoneme_times:
            print(f"  /{pt['phoneme']:4s}/  {pt['start']:.3f}s – {pt['end']:.3f}s")

    # 7. Formant analysis for ALL vowels in reference
    formant_results: list[FormantResult] = []
    for i, pt in enumerate(phoneme_times):
        phoneme_ipa = pt["phoneme"]
        w_ratio = weights[i] / total_weight if i < len(weights) else 0.0
        result = analyze_vowel_formants(
            audio_path=user_audio_path,
            start_time=pt["start"],
            end_time=pt["end"],
            phoneme_ipa=phoneme_ipa,
            word_duration=word_duration,
            expected_weight_ratio=w_ratio,
        )
        if result is not None:
            formant_results.append(result)

    # 7b. Consonant analysis
    consonant_results: list[ConsonantResult] = []
    for pt in phoneme_times:
        cr = analyze_consonant(
            audio_path=user_audio_path,
            start_time=pt["start"],
            end_time=pt["end"],
            phoneme_ipa=pt["phoneme"],
        )
        if cr is not None:
            consonant_results.append(cr)

    if debug and formant_results:
        print("\n[DEBUG] Formant-Ergebnisse:")
        for fr in formant_results:
            print(
                f"  /{fr.phoneme}/  F1={fr.f1_measured:.0f} Hz  F2={fr.f2_measured:.0f} Hz"
                f"  → {fr.diagnosis} (severity={fr.severity:.2f})"
            )

    if debug and consonant_results:
        print("\n[DEBUG] Konsonanten-Ergebnisse:")
        for cr in consonant_results:
            print(
                f"  /{cr.phoneme}/  COG={cr.measurement:.0f} Hz"
                f"  → {cr.diagnosis} (severity={cr.severity:.2f})"
            )

    # 8. Score fusion: merge IPA comparison with formant + consonant diagnoses
    comparison, formant_results, consonant_results = _fuse_scores(
        comparison, formant_results, ref_phonemes,
        consonant_results=consonant_results, debug=debug,
    )

    # 9. Generate feedback
    feedback = generate_feedback(
        comparison=comparison,
        formant_results=[fr for fr in formant_results if fr.diagnosis != "correct"],
        consonant_results=[cr for cr in consonant_results if cr.diagnosis != "correct"],
        word=word,
        recognised_word=recognised_text,
    )
    print("\n" + feedback)
    return feedback


def analyze_pronunciation(word: str, audio_path: str) -> dict:
    """Run the full pronunciation analysis pipeline without any I/O.

    This is the API-friendly counterpart of run_single_word(). It does NOT
    play audio, record from mic, print anything, or generate TTS.

    Args:
        word: The German word to assess.
        audio_path: Path to the user's recorded audio file.

    Returns:
        A structured dict from generate_feedback_data().
    """
    # 1. Reference IPA
    reference_ipa = text_to_ipa(word)
    ref_phonemes = ipa_to_phoneme_list(reference_ipa)

    # 2. Whisper transcription → IPA
    transcript = transcribe_and_align(audio_path, prompt=word)
    recognised_text = transcript.get("text", "").strip()
    predicted_ipa = text_to_ipa(recognised_text) if recognised_text else ""

    print(f"[DEBUG] Word: {word!r}  Recognised: {recognised_text!r}")
    print(f"[DEBUG] Reference IPA: /{reference_ipa}/  Predicted IPA: /{predicted_ipa}/")

    # 3. IPA comparison (edit-distance alignment)
    comparison = compare(reference_ipa, predicted_ipa)

    # 4. Estimate phoneme times from word-level alignment
    word_segments = transcript.get("word_segments", [])
    if word_segments:
        word_start = word_segments[0]["start"]
        word_end = word_segments[-1]["end"]
    else:
        word_start, word_end = 0.0, 1.0

    phoneme_times = estimate_phoneme_times(ref_phonemes, word_start, word_end)
    word_duration = word_end - word_start

    # Compute weight ratios for duration analysis
    weights = [phoneme_weight(ph) for ph in ref_phonemes]
    total_weight = sum(weights) or 1.0

    # 5. Formant analysis for ALL vowels in reference
    formant_results: list[FormantResult] = []
    for i, pt in enumerate(phoneme_times):
        w_ratio = weights[i] / total_weight if i < len(weights) else 0.0
        result = analyze_vowel_formants(
            audio_path=audio_path,
            start_time=pt["start"],
            end_time=pt["end"],
            phoneme_ipa=pt["phoneme"],
            word_duration=word_duration,
            expected_weight_ratio=w_ratio,
        )
        if result is not None:
            formant_results.append(result)

    # 5b. Consonant analysis for analyzable consonants
    consonant_results: list[ConsonantResult] = []
    for pt in phoneme_times:
        cr = analyze_consonant(
            audio_path=audio_path,
            start_time=pt["start"],
            end_time=pt["end"],
            phoneme_ipa=pt["phoneme"],
        )
        if cr is not None:
            consonant_results.append(cr)

    # 6. Score fusion
    comparison, formant_results, consonant_results = _fuse_scores(
        comparison, formant_results, ref_phonemes,
        consonant_results=consonant_results,
    )

    for fr in formant_results:
        dur_info = ""
        if fr.duration_diagnosis:
            dur_info = f", duration={fr.duration_diagnosis} ratio={fr.duration_ratio:.1f}"
        print(
            f"[DEBUG] Formant /{fr.phoneme}/: F1={fr.f1_measured:.0f} F2={fr.f2_measured:.0f}"
            f"  → {fr.diagnosis} (severity={fr.severity:.2f}, likely={fr.likely_actual}{dur_info})"
        )
    for cr in consonant_results:
        print(
            f"[DEBUG] Consonant /{cr.phoneme}/: COG={cr.measurement:.0f} Hz"
            f"  → {cr.diagnosis} (severity={cr.severity:.2f}, likely={cr.likely_actual})"
        )
    print(f"[DEBUG] Final score: {comparison.score:.2f}")

    # 7. Return structured data
    return generate_feedback_data(
        comparison=comparison,
        formant_results=[fr for fr in formant_results if fr.diagnosis != "correct"],
        consonant_results=[cr for cr in consonant_results if cr.diagnosis != "correct"],
        word=word,
        recognised_word=recognised_text,
    )


def _fuse_scores(
    comparison: ComparisonResult,
    formant_results: list[FormantResult],
    ref_phonemes: list[str],
    consonant_results: list[ConsonantResult] | None = None,
    debug: bool = False,
) -> tuple[ComparisonResult, list[FormantResult], list[ConsonantResult]]:
    """Fuse IPA comparison scores with formant and consonant analysis results.

    Rules:
    - If formant says "correct" but IPA said error → trust formant, boost score
    - If formant says error but IPA said match → trust formant, add "quality" error
    - Consonant analysis is always authoritative (Whisper masks these errors)

    Returns:
        Updated (ComparisonResult, formant_results, consonant_results).
    """
    if consonant_results is None:
        consonant_results = []

    formant_by_phoneme = {fr.phoneme: fr for fr in formant_results}

    # Build sets for quick lookup
    error_phonemes = {err.reference for err in comparison.errors if err.reference}
    matched_phonemes = set(ref_phonemes) - error_phonemes

    new_errors = list(comparison.errors)
    new_phoneme_scores = list(comparison.phoneme_scores)

    # --- Formant fusion (vowels) ---
    for fr in formant_results:
        ph = fr.phoneme

        if ph in error_phonemes and fr.diagnosis == "correct":
            new_errors = [
                e for e in new_errors
                if e.reference != ph
            ]
            for i, ref_ph in enumerate(ref_phonemes):
                if ref_ph == ph and i < len(new_phoneme_scores):
                    new_phoneme_scores[i] = max(new_phoneme_scores[i], 0.9)
                    break

            if debug:
                print(f"[DEBUG] Fusion: /{ph}/ IPA-Fehler überschrieben durch Formant (korrekt)")

        elif ph in matched_phonemes and fr.diagnosis != "correct":
            is_whisper_masked = ph in _WHISPER_MASKED_VOWELS
            threshold = 0.3 if is_whisper_masked else 0.5

            if fr.severity > threshold:
                db_entry = lookup(ph)
                new_errors.append(PhonemeError(
                    position=ref_phonemes.index(ph) if ph in ref_phonemes else 0,
                    reference=ph,
                    predicted=fr.likely_actual,
                    error_type="quality",
                    db_entry=db_entry,
                    is_expected_substitution=False,
                ))
                for i, ref_ph in enumerate(ref_phonemes):
                    if ref_ph == ph and i < len(new_phoneme_scores):
                        if is_whisper_masked:
                            if fr.severity > 0.7:
                                new_phoneme_scores[i] = 0.0
                            else:
                                new_phoneme_scores[i] = max(
                                    0.0, 1.0 - fr.severity * 1.2,
                                )
                        else:
                            penalty = fr.severity * 0.7
                            new_phoneme_scores[i] = max(
                                0.0, new_phoneme_scores[i] - penalty,
                            )
                        break

                if debug:
                    print(
                        f"[DEBUG] Fusion: /{ph}/ Qualitätsfehler (Vokal)"
                        f" severity={fr.severity:.2f}"
                    )

    # --- Consonant fusion ---
    # Consonant acoustic analysis is always authoritative because Whisper
    # cannot detect consonant-level errors (it outputs the correct word).
    for cr in consonant_results:
        ph = cr.phoneme
        if cr.diagnosis != "correct" and cr.severity > 0.3:
            db_entry = lookup(ph)
            new_errors.append(PhonemeError(
                position=ref_phonemes.index(ph) if ph in ref_phonemes else 0,
                reference=ph,
                predicted=cr.likely_actual,
                error_type="quality",
                db_entry=db_entry,
                is_expected_substitution=db_entry.typical_substitution == cr.likely_actual if db_entry and cr.likely_actual else False,
            ))
            # Authoritative scoring (same as Whisper-masked vowels)
            for i, ref_ph in enumerate(ref_phonemes):
                if ref_ph == ph and i < len(new_phoneme_scores):
                    if cr.severity > 0.7:
                        new_phoneme_scores[i] = 0.0
                    else:
                        new_phoneme_scores[i] = max(
                            0.0, 1.0 - cr.severity * 1.2,
                        )
                    break

            if debug:
                print(
                    f"[DEBUG] Fusion: /{ph}/ Qualitätsfehler (Konsonant)"
                    f" severity={cr.severity:.2f}"
                )

    # --- Duration fusion (vowel length) ---
    for fr in formant_results:
        if fr.duration_diagnosis is not None:
            ph = fr.phoneme
            # Duration error severity based on how far off the ratio is
            if fr.duration_ratio > 1.8:
                dur_severity = min(1.0, (fr.duration_ratio - 1.8) / 1.5)
            elif fr.duration_ratio < 0.5:
                dur_severity = min(1.0, (0.5 - fr.duration_ratio) / 0.5)
            else:
                dur_severity = 0.0

            if dur_severity > 0.0:
                db_entry = lookup(ph)
                new_errors.append(PhonemeError(
                    position=ref_phonemes.index(ph) if ph in ref_phonemes else 0,
                    reference=ph,
                    predicted=None,
                    error_type="quality",
                    db_entry=db_entry,
                    is_expected_substitution=False,
                ))
                for i, ref_ph in enumerate(ref_phonemes):
                    if ref_ph == ph and i < len(new_phoneme_scores):
                        penalty = dur_severity * 0.5
                        new_phoneme_scores[i] = max(
                            0.0, new_phoneme_scores[i] - penalty,
                        )
                        break

                if debug:
                    print(
                        f"[DEBUG] Fusion: /{ph}/ Dauer-Fehler"
                        f" ({fr.duration_diagnosis}, ratio={fr.duration_ratio:.1f})"
                    )

    # Recompute overall score
    if new_phoneme_scores:
        overall_score = sum(new_phoneme_scores) / len(new_phoneme_scores)
        overall_score = max(0.0, min(1.0, overall_score))
    else:
        overall_score = comparison.score

    fused_comparison = ComparisonResult(
        reference_ipa=comparison.reference_ipa,
        predicted_ipa=comparison.predicted_ipa,
        alignment=comparison.alignment,
        errors=new_errors,
        score=overall_score,
        phoneme_scores=new_phoneme_scores,
    )

    return fused_comparison, formant_results, consonant_results
