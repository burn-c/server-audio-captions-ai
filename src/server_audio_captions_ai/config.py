"""Runtime settings loaded from environment variables."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path

_TRUE_VALUES = {"1", "true", "yes", "on"}
_FALSE_VALUES = {"0", "false", "no", "off"}


def _env_bool(env: Mapping[str, str], name: str, default: bool) -> bool:
    raw = env.get(name)
    if raw is None or not raw.strip():
        return default

    value = raw.strip().lower()
    if value in _TRUE_VALUES:
        return True
    if value in _FALSE_VALUES:
        return False
    raise ValueError(f"{name} must be a boolean, got {raw!r}")


def _env_int(env: Mapping[str, str], name: str, default: int) -> int:
    raw = env.get(name)
    if raw is None or not raw.strip():
        return default

    try:
        return int(raw)
    except ValueError as exc:
        raise ValueError(f"{name} must be an integer, got {raw!r}") from exc


def _env_str(env: Mapping[str, str], name: str, default: str) -> str:
    raw = env.get(name)
    if raw is None or not raw.strip():
        return default
    return raw.strip()


def _env_origins(env: Mapping[str, str], name: str, default: tuple[str, ...]) -> tuple[str, ...]:
    raw = env.get(name)
    if raw is None or not raw.strip():
        return default

    origins = tuple(origin.strip() for origin in raw.split(",") if origin.strip())
    return origins or default


@dataclass(frozen=True, slots=True)
class Settings:
    """Immutable configuration for the audio captions server."""

    host: str = "0.0.0.0"
    port: int = 5001
    debug: bool = False
    model_name: str = "suno/bark-small"
    voice_preset: str = "v2/pt_speaker_8"
    audio_dir: Path = Path("audio")
    max_text_length: int = 500
    max_content_length: int = 1_000_000
    cors_origins: tuple[str, ...] = ("*",)

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build settings from ``CAPTIONS_*`` environment variables."""
        values = os.environ if env is None else env
        defaults = cls()

        return cls(
            host=_env_str(values, "CAPTIONS_HOST", defaults.host),
            port=_env_int(values, "CAPTIONS_PORT", defaults.port),
            debug=_env_bool(values, "CAPTIONS_DEBUG", defaults.debug),
            model_name=_env_str(values, "CAPTIONS_MODEL_NAME", defaults.model_name),
            voice_preset=_env_str(values, "CAPTIONS_VOICE_PRESET", defaults.voice_preset),
            audio_dir=Path(_env_str(values, "CAPTIONS_AUDIO_DIR", str(defaults.audio_dir))),
            max_text_length=_env_int(values, "CAPTIONS_MAX_TEXT_LENGTH", defaults.max_text_length),
            max_content_length=_env_int(
                values, "CAPTIONS_MAX_CONTENT_LENGTH", defaults.max_content_length
            ),
            cors_origins=_env_origins(values, "CAPTIONS_CORS_ORIGINS", defaults.cors_origins),
        )
