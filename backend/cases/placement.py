import random

from .models import Noun


def get_placement_nouns():
    """Return 8 nouns for the placement test: 3 masc, 2 fem, 3 neuter."""
    masc = list(Noun.objects.filter(gender="M").values_list("id", flat=True))
    fem = list(Noun.objects.filter(gender="F").values_list("id", flat=True))
    neut = list(Noun.objects.filter(gender="N").values_list("id", flat=True))

    chosen_ids = (
        random.sample(masc, min(3, len(masc)))
        + random.sample(fem, min(2, len(fem)))
        + random.sample(neut, min(3, len(neut)))
    )
    random.shuffle(chosen_ids)

    nouns = Noun.objects.filter(id__in=chosen_ids)
    noun_map = {n.id: n for n in nouns}
    return [noun_map[nid] for nid in chosen_ids]


def score_placement(answers):
    """Score placement test answers.

    Args:
        answers: list of {"noun_id": int, "given": "der"|"die"|"das", "expected": str}

    Returns:
        dict with batch_size and neuter_boost
    """
    total_correct = sum(1 for a in answers if a["given"] == a["expected"])
    neuter_correct = sum(
        1 for a in answers
        if a["expected"] == "das" and a["given"] == "das"
    )

    if total_correct >= 6 and neuter_correct >= 1:
        return {"batch_size": 20, "neuter_boost": False}
    elif total_correct >= 4:
        return {"batch_size": 15, "neuter_boost": True}
    else:
        return {"batch_size": 8, "neuter_boost": True}
