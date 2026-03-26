TRIALS_PER_SESSION = 10

PLACEMENT_NOUN_COUNT = 8
PLACEMENT_MASC_COUNT = 3
PLACEMENT_FEM_COUNT = 2
PLACEMENT_NEUT_COUNT = 3

TRIAL_NOUN_COUNT = 3


def ids_by_gender(noun_rows):
    """Partition an iterable of (id, gender) rows into per-gender id lists."""
    buckets: dict[str, list[int]] = {"M": [], "F": [], "N": []}
    for noun_id, gender in noun_rows:
        buckets[gender].append(noun_id)
    return buckets
