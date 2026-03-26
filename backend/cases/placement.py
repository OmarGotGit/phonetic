import random

from .constants import (
    PLACEMENT_FEM_COUNT,
    PLACEMENT_MASC_COUNT,
    PLACEMENT_NEUT_COUNT,
    ids_by_gender,
)
from .models import Noun


def get_placement_nouns():
    """Return 8 nouns for the placement test: 3 masc, 2 fem, 3 neuter."""
    all_noun_rows = Noun.objects.values_list("id", "gender")
    gender_ids = ids_by_gender(all_noun_rows)

    chosen_ids = (
        random.sample(gender_ids["M"], min(PLACEMENT_MASC_COUNT, len(gender_ids["M"])))
        + random.sample(gender_ids["F"], min(PLACEMENT_FEM_COUNT, len(gender_ids["F"])))
        + random.sample(gender_ids["N"], min(PLACEMENT_NEUT_COUNT, len(gender_ids["N"])))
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
