"""Audio captions server: turn captions into narrated audio with Bark."""

from __future__ import annotations

from .app import create_app
from .config import Settings

__all__ = ["Settings", "create_app", "main"]
__version__ = "0.1.0"


def main() -> None:
    """Run the development server using the configured settings."""
    settings = Settings.from_env()
    create_app(settings).run(
        host=settings.host,
        port=settings.port,
        debug=settings.debug,
    )
