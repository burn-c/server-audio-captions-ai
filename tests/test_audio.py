from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from scipy.io import wavfile

from server_audio_captions_ai.utils.audio import save_audio, to_pcm16


def test_save_audio_creates_directory_and_file(tmp_path: Path) -> None:
    audio = np.arange(100, dtype=np.int16)
    path = save_audio(audio, 24000, file_id="abc", audio_dir=tmp_path / "audio")

    assert path == tmp_path / "audio" / "abc.wav"
    assert path.exists()

    sample_rate, samples = wavfile.read(path)
    assert sample_rate == 24000
    np.testing.assert_array_equal(samples, audio)


def test_save_audio_generates_uuid_name(tmp_path: Path) -> None:
    path = save_audio(np.zeros(10, dtype=np.int16), 16000, audio_dir=tmp_path / "audio")

    assert path.parent == tmp_path / "audio"
    assert path.suffix == ".wav"
    assert len(path.stem) == 36


def test_to_pcm16_scales_float_range() -> None:
    samples = to_pcm16(np.array([-1.0, 0.0, 1.0], dtype=np.float32))

    assert samples.dtype == np.int16
    np.testing.assert_array_equal(samples, np.array([-32767, 0, 32767], dtype=np.int16))


def test_to_pcm16_squeezes_and_clips() -> None:
    samples = to_pcm16(np.array([[-40000.0, 0.0, 40000.0]], dtype=np.float32))

    np.testing.assert_array_equal(samples, np.array([-32768, 0, 32767], dtype=np.int16))


def test_to_pcm16_scales_floats_above_unit_range() -> None:
    samples = to_pcm16(np.array([-1.25, 0.0, 1.25], dtype=np.float32))

    np.testing.assert_array_equal(samples, np.array([-32768, 0, 32767], dtype=np.int16))


def test_to_pcm16_keeps_float_samples_already_in_pcm_scale() -> None:
    samples = to_pcm16(np.array([-16000.0, 0.0, 16000.0], dtype=np.float32))

    np.testing.assert_array_equal(samples, np.array([-16000, 0, 16000], dtype=np.int16))


def test_to_pcm16_keeps_int16_samples() -> None:
    audio = np.array([1, -1, 32000], dtype=np.int16)

    assert to_pcm16(audio) is audio


@pytest.mark.parametrize("sample_rate", [16000, 24000, 44100])
def test_save_audio_preserves_sample_rate(tmp_path: Path, sample_rate: int) -> None:
    path = save_audio(np.zeros(5, dtype=np.int16), sample_rate, audio_dir=tmp_path)

    written_rate, _ = wavfile.read(path)
    assert written_rate == sample_rate
