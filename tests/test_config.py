from __future__ import annotations

from pathlib import Path

import pytest

from server_audio_captions_ai.config import Settings


def test_defaults() -> None:
    settings = Settings.from_env({})

    assert settings.host == "0.0.0.0"
    assert settings.port == 5000
    assert settings.debug is False
    assert settings.model_name == "suno/bark-small"
    assert settings.voice_preset == "v2/pt_speaker_8"
    assert settings.audio_dir == Path("audio")
    assert settings.max_text_length == 500
    assert settings.cors_origins == ("*",)


def test_reads_values_from_env() -> None:
    settings = Settings.from_env(
        {
            "CAPTIONS_HOST": "127.0.0.1",
            "CAPTIONS_PORT": "8080",
            "CAPTIONS_DEBUG": "true",
            "CAPTIONS_MODEL_NAME": "suno/bark",
            "CAPTIONS_VOICE_PRESET": "v2/en_speaker_1",
            "CAPTIONS_AUDIO_DIR": "/tmp/audio",
            "CAPTIONS_MAX_TEXT_LENGTH": "120",
            "CAPTIONS_MAX_CONTENT_LENGTH": "2048",
            "CAPTIONS_CORS_ORIGINS": "http://localhost:5173, https://example.com",
        }
    )

    assert settings.host == "127.0.0.1"
    assert settings.port == 8080
    assert settings.debug is True
    assert settings.model_name == "suno/bark"
    assert settings.voice_preset == "v2/en_speaker_1"
    assert settings.audio_dir == Path("/tmp/audio")
    assert settings.max_text_length == 120
    assert settings.max_content_length == 2048
    assert settings.cors_origins == ("http://localhost:5173", "https://example.com")


@pytest.mark.parametrize("value", ["1", "true", "YES", "on"])
def test_accepts_true_booleans(value: str) -> None:
    assert Settings.from_env({"CAPTIONS_DEBUG": value}).debug is True


@pytest.mark.parametrize("value", ["0", "false", "No", "off"])
def test_accepts_false_booleans(value: str) -> None:
    assert Settings.from_env({"CAPTIONS_DEBUG": value}).debug is False


def test_rejects_invalid_boolean() -> None:
    with pytest.raises(ValueError, match="CAPTIONS_DEBUG"):
        Settings.from_env({"CAPTIONS_DEBUG": "maybe"})


def test_rejects_invalid_integer() -> None:
    with pytest.raises(ValueError, match="CAPTIONS_PORT"):
        Settings.from_env({"CAPTIONS_PORT": "abc"})


def test_blank_values_fall_back_to_defaults() -> None:
    settings = Settings.from_env({"CAPTIONS_PORT": "  ", "CAPTIONS_CORS_ORIGINS": " , "})

    assert settings.port == 5000
    assert settings.cors_origins == ("*",)
