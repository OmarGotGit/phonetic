from django.db.models import Count, Q

from .models import Answer


def detect_error_patterns(session_key):
    """Analyze answers to detect systematic gender-assignment errors.

    Returns a list of detected patterns, e.g.:
        [{"pattern": "NEUTER_AS_MASCULINE", "rate": 0.45, ...}]
    """
    answers = Answer.objects.filter(session__session_key=session_key)
    if not answers.exists():
        return []

    patterns = []

    # NEUTER_AS_MASCULINE: learner assigns "der" to neuter nouns >40% of the time
    neuter_answers = answers.filter(expected="das")
    if neuter_answers.count() >= 5:
        neuter_as_masc = neuter_answers.filter(given="der").count()
        rate = neuter_as_masc / neuter_answers.count()
        if rate > 0.4:
            patterns.append({
                "pattern": "NEUTER_AS_MASCULINE",
                "rate": round(rate, 2),
                "hint": "Many das-nouns are being placed under der. "
                        "Remember: das is a separate category with no Arabic equivalent.",
            })

    # FEMININE_DEFAULT: learner uses "die" for everything >50% of the time
    total = answers.count()
    if total >= 10:
        die_count = answers.filter(given="die").count()
        rate = die_count / total
        if rate > 0.5:
            patterns.append({
                "pattern": "FEMININE_DEFAULT",
                "rate": round(rate, 2),
                "hint": "You are choosing die very often. "
                        "Try to listen carefully — der and das sound different from die.",
            })

    return patterns


def get_intervention(session_key, noun):
    """Check if the learner has 3+ consecutive errors on the same noun.

    Returns a hint dict or None.
    """
    recent = (
        Answer.objects.filter(
            session__session_key=session_key,
            noun=noun,
        )
        .order_by("-created_at")[:3]
    )

    if len(recent) < 3:
        return None

    if all(not a.is_correct for a in recent):
        return {
            "noun_id": noun.id,
            "word": noun.word,
            "hint": f"This word is {noun.get_article()} {noun.word}. "
                    f"Try to remember: {noun.get_article()}!",
        }

    return None
