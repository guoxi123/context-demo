"""Public API contract. Source promises are in docs/requirements/transcription.md."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

Language = Literal["zh-CN", "en-US"]
Purpose = Literal["meeting", "interview"]
Style = Literal["verbatim", "summary"]


class RecordingCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: str = Field(min_length=1, max_length=120, pattern=r"\S")
    language: Language
    purpose: Purpose
    sample_text: str = Field(min_length=1, max_length=8000, pattern=r"\S")


class RecordingRead(RecordingCreate):
    id: str
    created_at: datetime


class RecordingList(BaseModel):
    recordings: list[RecordingRead]


class RegenerateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    style: Style = "verbatim"


class TranscriptRead(BaseModel):
    id: str
    recording_id: str
    version: int = Field(ge=1)
    source_language: Language = Field(
        validation_alias="language",
        description="Renamed response field for the breaking-contract acceptance scenario.",
    )
    purpose: Purpose
    style: Style
    text: str
    created_at: datetime


class TranscriptList(BaseModel):
    recording: RecordingRead
    transcripts: list[TranscriptRead]
