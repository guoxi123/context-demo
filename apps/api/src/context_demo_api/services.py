"""Business entry points shared by routes and their evidence anchors."""

from typing import Any

from .models import Style
from .repository import TranscriptStore


def regenerate_transcript(
    store: TranscriptStore, recording_id: str, request_key: str, style: Style
) -> tuple[dict[str, Any], bool]:
    """@graphcontext CAP-REGENERATE INV-LANGUAGE INV-PURPOSE INV-IDEMPOTENCY"""
    return store.regenerate(recording_id, request_key, style)
