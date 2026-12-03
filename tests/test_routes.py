from __future__ import annotations

from pathlib import Path

import pytest

from server_audio_captions_ai.app import create_app
from server_audio_captions_ai.config import Settings
from server_audio_captions_ai.models.text_to_audio import TextToAudioError


def test_hello(client) -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert response.data == b"Hello"


def test_health(client) -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {
        "status": "ok",
        "model": "test/bark-tiny",
        "voice_preset": "v2/en_speaker_1",
    }


def test_text_to_audio_returns_audio_url(client, engine, settings: Settings) -> None:
    response = client.post("/text_to_audio", json={"text": "olá mundo"})

    assert response.status_code == 200
    payload = response.get_json()
    assert isinstance(payload, list)
    assert len(payload) == 1

    url = payload[0]["url"]
    assert url.startswith("/audio/")
    assert url.endswith(".wav")
    assert (settings.audio_dir / Path(url).name).exists()
    assert engine.calls == ["olá mundo"]


def test_text_to_audio_serves_the_generated_file(client) -> None:
    url = client.post("/text_to_audio", json={"text": "teste"}).get_json()[0]["url"]

    response = client.get(url)

    assert response.status_code == 200
    assert response.mimetype == "audio/x-wav"
    assert len(response.data) > 44  # WAV header + samples


def test_text_to_audio_strips_whitespace(client, engine) -> None:
    client.post("/text_to_audio", json={"text": "  legenda  "})

    assert engine.calls == ["legenda"]


@pytest.mark.parametrize(
    "body",
    [
        {"text": ""},
        {"text": "   "},
        {"text": 123},
        {},
        ["not", "an", "object"],
    ],
)
def test_text_to_audio_rejects_invalid_payload(client, engine, body) -> None:
    response = client.post("/text_to_audio", json=body)

    assert response.status_code == 400
    assert "error" in response.get_json()
    assert engine.calls == []


def test_text_to_audio_rejects_non_json_body(client, engine) -> None:
    response = client.post(
        "/text_to_audio",
        data="text=hello",
        content_type="application/x-www-form-urlencoded",
    )

    assert response.status_code == 400
    assert engine.calls == []


def test_text_to_audio_rejects_too_long_text(client, engine) -> None:
    response = client.post("/text_to_audio", json={"text": "x" * 21})

    assert response.status_code == 400
    assert "at most 20 characters" in response.get_json()["error"]
    assert engine.calls == []


def test_text_to_audio_returns_error_when_engine_fails(settings: Settings, failing_engine) -> None:
    client = create_app(settings, failing_engine).test_client()

    response = client.post("/text_to_audio", json={"text": "vai falhar"})

    assert response.status_code == 500
    assert response.get_json() == {"error": "Could not generate audio for the given text"}
    assert not settings.audio_dir.exists()


def test_text_to_audio_rejects_oversized_body(tmp_path: Path, engine) -> None:
    settings = Settings(audio_dir=tmp_path / "audio", max_content_length=50)
    client = create_app(settings, engine).test_client()

    response = client.post(
        "/text_to_audio",
        data='{"text": "' + "x" * 100 + '"}',
        content_type="application/json",
    )

    assert response.status_code == 413
    assert "error" in response.get_json()


def test_missing_audio_returns_404(client) -> None:
    response = client.get("/audio/does-not-exist.wav")

    assert response.status_code == 404


def test_audio_directory_traversal_is_blocked(client) -> None:
    response = client.get("/audio/..%2F..%2Fpyproject.toml")

    assert response.status_code == 404


def test_engine_error_type_is_exported() -> None:
    assert issubclass(TextToAudioError, RuntimeError)
