"""Text-to-audio pipeline backed by a Hugging Face Bark model."""

from __future__ import annotations

import threading
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

import numpy as np

Pipeline = Callable[[str], tuple[Any, int]]

_pipeline_cache: dict[tuple[str, str], Pipeline] = {}
_pipeline_lock = threading.Lock()


class TextToAudioError(RuntimeError):
    """Raised when the text-to-audio pipeline cannot be loaded or executed."""


@dataclass(frozen=True, slots=True)
class AudioResult:
    """Audio samples and their sample rate."""

    audio: np.ndarray
    sample_rate: int


def _as_numpy(audio: Any) -> np.ndarray:
    if hasattr(audio, "detach"):
        audio = audio.detach().cpu().numpy()
    return np.asarray(audio)


def load_pipeline(model_name: str, voice_preset: str) -> Pipeline:
    """Load the Bark processor/model and return a text-to-audio callable.

    Imports are local so the web app and the test suite can start without
    pulling PyTorch or downloading model weights.
    """
    import torch
    from transformers import AutoProcessor, BarkModel

    processor = AutoProcessor.from_pretrained(model_name)
    model = BarkModel.from_pretrained(model_name)
    model.eval()
    sample_rate = int(model.generation_config.sample_rate)

    def speak(text: str) -> tuple[Any, int]:
        inputs = processor(text, voice_preset=voice_preset)
        with torch.inference_mode():
            audio = model.generate(**inputs)
        return audio, sample_rate

    return speak


def _get_cached_pipeline(model_name: str, voice_preset: str) -> Pipeline:
    key = (model_name, voice_preset)

    pipeline = _pipeline_cache.get(key)
    if pipeline is not None:
        return pipeline

    with _pipeline_lock:
        pipeline = _pipeline_cache.get(key)
        if pipeline is None:
            pipeline = load_pipeline(model_name, voice_preset)
            _pipeline_cache[key] = pipeline

    return pipeline


def clear_pipeline_cache() -> None:
    """Drop cached pipelines (used by tests)."""
    with _pipeline_lock:
        _pipeline_cache.clear()


class TextToAudio:
    """Lazy text-to-audio converter with a process-wide model cache."""

    def __init__(
        self,
        model_name: str = "suno/bark-small",
        voice_preset: str = "v2/pt_speaker_8",
    ) -> None:
        self.model_name = model_name
        self.voice_preset = voice_preset
        self._pipeline: Pipeline | None = None
        self._lock = threading.Lock()

    def _get_pipeline(self) -> Pipeline:
        if self._pipeline is not None:
            return self._pipeline

        with self._lock:
            if self._pipeline is None:
                try:
                    self._pipeline = _get_cached_pipeline(self.model_name, self.voice_preset)
                except Exception as exc:
                    raise TextToAudioError(f"Could not load model {self.model_name!r}") from exc

        return self._pipeline

    def convert(self, text: str) -> AudioResult:
        """Convert ``text`` into audio samples."""
        try:
            audio, sample_rate = self._get_pipeline()(text)
        except TextToAudioError:
            raise
        except Exception as exc:
            raise TextToAudioError("Could not convert text to audio") from exc

        return AudioResult(audio=_as_numpy(audio), sample_rate=int(sample_rate))
