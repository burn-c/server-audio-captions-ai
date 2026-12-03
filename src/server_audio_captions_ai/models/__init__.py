"""Model adapters for the audio captions server."""

from .text_to_audio import AudioResult, TextToAudio, TextToAudioError

__all__ = ["AudioResult", "TextToAudio", "TextToAudioError"]
