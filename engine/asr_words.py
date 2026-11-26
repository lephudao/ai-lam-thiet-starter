"""Starter stand-in for the studio's Whisper word alignment (templates/asr_words.py).

The kit does not ship whisper.cpp, so a beat's `at` phrase is always timed from its position in the
sentence text (motion_composer falls back to that whenever this returns None).
"""

from __future__ import annotations


def phrase_time(text: str, words: list, at: str) -> float | None:
    """No heard-word timings in the starter: let the caller use text-proportional timing."""
    return None
