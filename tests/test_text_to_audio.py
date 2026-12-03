from __future__ import annotations

import numpy as np
import pytest

from server_audio_captions_ai.models import text_to_audio
from server_audio_captions_ai.models.text_to_audio import (
    TextToAudio,
    TextToAudioError,
)


@pytest.fixture(autouse=True)
def _clear_cache():
    text_to_audio.clear_pipeline_cache()
    yield
    text_to_audio.clear_pipeline_cache()


def test_convert_returns_numpy_audio(monkeypatch) -> None:
    def fake_load(model_name: str, voice_preset: str):
        assert model_name == "test/model"
        assert voice_preset == "v2/pt_speaker_8"

        def speak(text: str):
            assert text == "olá"
            return np.zeros((1, 16), dtype=np.int16), 24000

        return speak

    monkeypatch.setattr(text_to_audio, "load_pipeline", fake_load)

    result = TextToAudio("test/model", "v2/pt_speaker_8").convert("olá")

    assert result.sample_rate == 24000
    assert result.audio.shape == (1, 16)
    assert result.audio.dtype == np.int16


def test_pipeline_is_loaded_once_across_instances(monkeypatch) -> None:
    calls: list[tuple[str, str]] = []

    def fake_load(model_name: str, voice_preset: str):
        calls.append((model_name, voice_preset))
        return lambda text: (np.zeros(8, dtype=np.int16), 16000)

    monkeypatch.setattr(text_to_audio, "load_pipeline", fake_load)

    TextToAudio("test/model", "v2/pt_speaker_8").convert("um")
    TextToAudio("test/model", "v2/pt_speaker_8").convert("dois")

    assert calls == [("test/model", "v2/pt_speaker_8")]


def test_failed_load_raises_text_to_audio_error(monkeypatch) -> None:
    def fake_load(model_name: str, voice_preset: str):
        raise OSError("model unavailable")

    monkeypatch.setattr(text_to_audio, "load_pipeline", fake_load)
    engine = TextToAudio("test/model", "v2/pt_speaker_8")

    with pytest.raises(TextToAudioError, match="Could not load model"):
        engine.convert("olá")

    assert engine._pipeline is None


def test_failed_generation_raises_text_to_audio_error(monkeypatch) -> None:
    def fake_load(model_name: str, voice_preset: str):
        def speak(text: str):
            raise RuntimeError("inference failed")

        return speak

    monkeypatch.setattr(text_to_audio, "load_pipeline", fake_load)

    with pytest.raises(TextToAudioError, match="Could not convert text to audio"):
        TextToAudio("test/model", "v2/pt_speaker_8").convert("olá")


def test_numpy_audio_is_not_copied(monkeypatch) -> None:
    audio = np.zeros((1, 4), dtype=np.int16)

    monkeypatch.setattr(
        text_to_audio, "load_pipeline", lambda model_name, voice_preset: lambda text: (audio, 8000)
    )

    result = TextToAudio("test/model", "v2/pt_speaker_8").convert("olá")

    assert result.audio is audio
