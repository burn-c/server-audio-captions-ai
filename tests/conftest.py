from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest

from server_audio_captions_ai.app import create_app
from server_audio_captions_ai.config import Settings
from server_audio_captions_ai.models.text_to_audio import AudioResult


class FakeEngine:
    def __init__(self, fail: bool = False) -> None:
        self.calls: list[str] = []
        self.fail = fail

    def convert(self, text: str) -> AudioResult:
        self.calls.append(text)
        if self.fail:
            from server_audio_captions_ai.models.text_to_audio import TextToAudioError

            raise TextToAudioError("boom")
        samples = np.zeros(800, dtype=np.int16)
        return AudioResult(audio=samples, sample_rate=24000)


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings(
        audio_dir=tmp_path / "audio",
        max_text_length=20,
        model_name="test/bark-tiny",
        voice_preset="v2/en_speaker_1",
    )


@pytest.fixture
def engine() -> FakeEngine:
    return FakeEngine()


@pytest.fixture
def failing_engine() -> FakeEngine:
    return FakeEngine(fail=True)


@pytest.fixture
def app(settings: Settings, engine: FakeEngine):
    return create_app(settings, engine)


@pytest.fixture
def client(app):
    return app.test_client()
