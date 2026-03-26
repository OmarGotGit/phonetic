import random

from django.db.models import Count, Q

from .models import Answer, Noun


def _get_error_weights(session_key):
    """Return a dict of {noun_id: error_count} for weighting selection."""
    error_counts = (
        Answer.objects.filter(
            session__session_key=session_key,
            is_correct=False,
        )
        .values("noun_id")
        .annotate(errors=Count("id"))
    )
    return {row["noun_id"]: row["errors"] for row in error_counts}


def _weighted_choice(noun_ids, weights, exclude=None):
    """Pick a noun_id with probability proportional to weight.

    Nouns with more errors get higher weight. Nouns with no errors get weight 1.
    """
    if exclude is None:
        exclude = set()
    candidates = [nid for nid in noun_ids if nid not in exclude]
    if not candidates:
        return random.choice(noun_ids)

    w = [weights.get(nid, 0) + 1 for nid in candidates]
    return random.choices(candidates, weights=w, k=1)[0]


def _get_previous_noun_ids(session):
    """Get noun IDs from the most recent trial in this session."""
    recent = (
        Answer.objects.filter(session=session)
        .order_by("-created_at")[:3]
        .values_list("noun_id", flat=True)
    )
    return set(recent)


def select_trial(session):
    """Pick 3 nouns for a trial — one per gender, weighted by errors.

    - Avoids repeating nouns from the previous trial in the same session.
    - Weights nouns with more errors to appear more often.
    """
    error_weights = _get_error_weights(session.session_key)
    previous = _get_previous_noun_ids(session)

    masc_ids = list(Noun.objects.filter(gender="M").values_list("id", flat=True))
    fem_ids = list(Noun.objects.filter(gender="F").values_list("id", flat=True))
    neut_ids = list(Noun.objects.filter(gender="N").values_list("id", flat=True))

    chosen_ids = [
        _weighted_choice(masc_ids, error_weights, exclude=previous),
        _weighted_choice(fem_ids, error_weights, exclude=previous),
        _weighted_choice(neut_ids, error_weights, exclude=previous),
    ]
    random.shuffle(chosen_ids)

    nouns = Noun.objects.filter(id__in=chosen_ids)
    noun_map = {n.id: n for n in nouns}
    return [noun_map[nid] for nid in chosen_ids]


def evaluate_answers(nouns, placements):
    """Check each placement against the correct article.

    Args:
        nouns: list of Noun instances in this trial
        placements: list of dicts with {"noun_id": int, "bucket": "der"|"die"|"das"}

    Returns:
        list of dicts with {"noun_id", "word", "expected", "given", "is_correct"}
    """
    noun_map = {n.id: n for n in nouns}
    results = []
    for p in placements:
        noun = noun_map[p["noun_id"]]
        expected = noun.get_article()
        given = p["bucket"]
        results.append({
            "noun_id": noun.id,
            "word": noun.word,
            "expected": expected,
            "given": given,
            "is_correct": expected == given,
        })
    return results
