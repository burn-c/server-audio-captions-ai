"""High-level model entry points."""

from __future__ import annotations

from .text_to_audio import AudioResult, TextToAudio

_default_engine: TextToAudio | None = None


def get_engine() -> TextToAudio:
    """Return the shared text-to-audio engine."""
    global _default_engine
    if _default_engine is None:
        _default_engine = TextToAudio()
    return _default_engine


def convert_text_to_audio(text: str) -> AudioResult:
    """Convert text to audio using the default engine."""
    return get_engine().convert(text)
