"""Persist generated audio samples as WAV files."""

from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

import numpy as np
from scipy.io import wavfile


def to_pcm16(audio: np.ndarray | Any) -> np.ndarray:
    """Convert arbitrary audio samples to 16-bit PCM.

    Bark usually returns ``int16`` samples, but tests and alternative backends
    may produce floats. Floats in the ``[-1, 1]`` range are scaled to the PCM
    range; other floats are only clipped.
    """
    samples = np.asarray(audio).squeeze()

    if samples.dtype == np.int16:
        return samples

    if np.issubdtype(samples.dtype, np.floating):
        if samples.size and float(np.max(np.abs(samples))) <= 1.0:
            samples = samples * 32767.0
        samples = np.clip(samples, -32768, 32767)

    return samples.astype(np.int16)


def save_audio(
    audio: np.ndarray | Any,
    sample_rate: int,
    file_id: uuid.UUID | str | None = None,
    audio_dir: Path | str = Path("audio"),
) -> Path:
    """Write ``audio`` to ``audio_dir/<file_id>.wav`` and return the path."""
    directory = Path(audio_dir)
    directory.mkdir(parents=True, exist_ok=True)

    name = str(file_id) if file_id is not None else str(uuid.uuid4())
    path = directory / f"{name}.wav"

    wavfile.write(path, rate=int(sample_rate), data=to_pcm16(audio))
    return path
