"""Tests for backend.wordbank.words."""

import pytest

from backend.wordbank.words import WordEntry, get_random_word, get_word


class TestGetWord:
    def test_lookup_existing_word(self):
        entry = get_word("schön")
        assert entry is not None
        assert entry.german == "schön"
        assert isinstance(entry, WordEntry)

    def test_lookup_case_insensitive(self):
        entry = get_word("Schön")
        assert entry is not None
        assert entry.german == "schön"

    def test_lookup_nonexistent_returns_none(self):
        assert get_word("Kartoffel") is None

    def test_entry_has_required_fields(self):
        entry = get_word("über")
        assert entry is not None
        assert entry.ipa  # non-empty
        assert entry.difficulty in (1, 2, 3)
        assert len(entry.target_phonemes) > 0
        assert entry.translation  # non-empty translation


class TestGetRandomWord:
    def test_returns_word_entry(self):
        entry = get_random_word()
        assert isinstance(entry, WordEntry)

    def test_filter_difficulty_1(self):
        for _ in range(20):
            entry = get_random_word(difficulty=1)
            assert entry.difficulty == 1

    def test_filter_difficulty_2(self):
        for _ in range(20):
            entry = get_random_word(difficulty=2)
            assert entry.difficulty == 2

    def test_filter_difficulty_3(self):
        for _ in range(20):
            entry = get_random_word(difficulty=3)
            assert entry.difficulty == 3

    def test_invalid_difficulty_falls_back_to_all(self):
        # Difficulty 99 matches nothing, so pool falls back to all words
        entry = get_random_word(difficulty=99)
        assert isinstance(entry, WordEntry)

    def test_no_difficulty_returns_any(self):
        difficulties_seen = set()
        for _ in range(100):
            entry = get_random_word()
            difficulties_seen.add(entry.difficulty)
        # With 100 draws we should see more than one tier
        assert len(difficulties_seen) > 1

    def test_word_entry_is_frozen(self):
        entry = get_random_word()
        with pytest.raises(AttributeError):
            entry.german = "changed"  # type: ignore[misc]
