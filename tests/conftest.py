"""Shared test fixtures for Phonetic test suite."""

from __future__ import annotations

import pytest

from backend.analysis.comparator import ComparisonResult, PhonemeError
from backend.feedback.contrastive_db import lookup


@pytest.fixture
def perfect_result() -> ComparisonResult:
    """A ComparisonResult representing a perfect pronunciation (score=1.0)."""
    return ComparisonResult(
        reference_ipa="ʃøːn",
        predicted_ipa="ʃøːn",
        alignment=[("ʃ", "ʃ"), ("øː", "øː"), ("n", "n")],
        errors=[],
        score=1.0,
        phoneme_scores=[1.0, 1.0, 1.0],
    )


@pytest.fixture
def error_result() -> ComparisonResult:
    """A ComparisonResult with typical Egyptian Arabic errors."""
    oe_entry = lookup("øː")
    p_entry = lookup("p")
    return ComparisonResult(
        reference_ipa="ʃøːnpʰaʊzə",
        predicted_ipa="ʃeːnbaʊzə",
        alignment=[
            ("ʃ", "ʃ"),
            ("øː", "eː"),
            ("n", "n"),
            ("p", "b"),
            ("aʊ", "aʊ"),
            ("z", "z"),
            ("ə", "ə"),
        ],
        errors=[
            PhonemeError(
                position=1,
                reference="øː",
                predicted="eː",
                error_type="substitution",
                db_entry=oe_entry,
                is_expected_substitution=True,
            ),
            PhonemeError(
                position=3,
                reference="p",
                predicted="b",
                error_type="substitution",
                db_entry=p_entry,
                is_expected_substitution=True,
            ),
        ],
        score=0.7,
        phoneme_scores=[1.0, 0.7, 1.0, 0.7, 1.0, 1.0, 1.0],
    )
