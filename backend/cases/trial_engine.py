import random

from .models import Noun


def select_trial(session):
    """Pick 3 nouns for a trial — one per gender."""
    masc = list(Noun.objects.filter(gender="M").values_list("id", flat=True))
    fem = list(Noun.objects.filter(gender="F").values_list("id", flat=True))
    neut = list(Noun.objects.filter(gender="N").values_list("id", flat=True))

    chosen_ids = [
        random.choice(masc),
        random.choice(fem),
        random.choice(neut),
    ]
    random.shuffle(chosen_ids)

    nouns = Noun.objects.filter(id__in=chosen_ids)
    # Preserve the shuffled order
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
