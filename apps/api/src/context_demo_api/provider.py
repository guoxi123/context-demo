"""Deterministic text fixture provider: no external speech or model service."""

from .models import Style


def render_transcript(sample_text: str, style: Style) -> str:
    if style == "summary":
        return sample_text.strip().splitlines()[0]
    return sample_text.strip()
