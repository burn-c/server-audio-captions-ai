"""Flask application exposing the text-to-audio API."""

from __future__ import annotations

import logging
import uuid
from pathlib import Path
from typing import Any

from flask import Blueprint, Flask, current_app, jsonify, request, send_from_directory
from flask_cors import CORS

from .config import Settings
from .models.text_to_audio import TextToAudio, TextToAudioError
from .utils.audio import save_audio

logger = logging.getLogger(__name__)

bp = Blueprint("captions", __name__)


def _settings() -> Settings:
    return current_app.config["SETTINGS"]


def _engine() -> Any:
    return current_app.config["ENGINE"]


def create_app(settings: Settings | None = None, engine: Any | None = None) -> Flask:
    """Create the Flask app.

    ``engine`` accepts any object with a ``convert(text) -> AudioResult``
    method, which keeps the HTTP layer testable without loading Bark.
    """
    settings = settings or Settings.from_env()
    app = Flask(__name__)
    app.config["SETTINGS"] = settings
    app.config["ENGINE"] = engine or TextToAudio(
        model_name=settings.model_name,
        voice_preset=settings.voice_preset,
    )
    app.config["MAX_CONTENT_LENGTH"] = settings.max_content_length

    CORS(app, resources={r"/*": {"origins": list(settings.cors_origins)}})
    app.register_blueprint(bp)

    @app.errorhandler(413)
    def payload_too_large(_error: Exception):
        return jsonify(error="Request body is too large"), 413

    return app


@bp.get("/")
def hello():
    return "Hello"


@bp.get("/health")
def health():
    settings = _settings()
    return jsonify(
        status="ok",
        model=settings.model_name,
        voice_preset=settings.voice_preset,
    )


@bp.post("/text_to_audio")
def text_to_audio():
    settings = _settings()
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify(error="Expected a JSON object with a 'text' field"), 400

    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify(error="'text' must be a non-empty string"), 400

    text = text.strip()
    if len(text) > settings.max_text_length:
        return (
            jsonify(
                error=(
                    f"'text' must have at most {settings.max_text_length} "
                    f"characters, got {len(text)}"
                )
            ),
            400,
        )

    try:
        result = _engine().convert(text)
    except TextToAudioError:
        logger.exception("Text-to-audio conversion failed")
        return jsonify(error="Could not generate audio for the given text"), 500

    file_id = uuid.uuid4()
    path = save_audio(
        result.audio,
        result.sample_rate,
        file_id=file_id,
        audio_dir=settings.audio_dir,
    )

    return jsonify([{"url": f"/audio/{path.name}"}])


@bp.get("/audio/<path:filename>")
def get_audio(filename: str):
    return send_from_directory(Path(_settings().audio_dir).resolve(), filename)
