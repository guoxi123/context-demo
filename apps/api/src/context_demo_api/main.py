"""HTTP contract for the recording workbench."""

import os
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Header, Request
from fastapi.responses import JSONResponse

from .errors import DomainError
from .models import (
    RecordingCreate,
    RecordingList,
    RecordingRead,
    RegenerateRequest,
    TranscriptList,
    TranscriptRead,
)
from .repository import TranscriptStore
from .services import regenerate_transcript


def create_app(database_path: Path | None = None) -> FastAPI:
    store = TranscriptStore(
        database_path or Path(os.getenv("CONTEXT_DEMO_DATABASE_PATH", ".data/context-demo.sqlite3"))
    )

    @asynccontextmanager
    async def lifespan(_application: FastAPI):
        store.initialize()
        yield

    application = FastAPI(title="Context Demo Recording API", version="1.0.0", lifespan=lifespan)

    @application.exception_handler(DomainError)
    async def domain_error(_request: Request, error: DomainError) -> JSONResponse:
        return JSONResponse(
            status_code=error.status,
            content={"error": {"code": error.code, "message": error.message}},
        )

    @application.get("/api/health", tags=["operations"])
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "context-demo-api"}

    @application.get("/api/recordings", response_model=RecordingList, tags=["recordings"])
    def list_recordings():
        return {"recordings": store.list_recordings()}

    @application.post(
        "/api/recordings", response_model=RecordingRead, status_code=201, tags=["recordings"]
    )
    def create_recording(request: RecordingCreate):
        return store.create_recording(request)

    @application.get(
        "/api/recordings/{recording_id}", response_model=RecordingRead, tags=["recordings"]
    )
    def get_recording(recording_id: str):
        return store.get_recording(recording_id)

    @application.get(
        "/api/recordings/{recording_id}/transcripts",
        response_model=TranscriptList,
        tags=["transcripts"],
    )
    def list_transcripts(recording_id: str):
        return {
            "recording": store.get_recording(recording_id),
            "transcripts": store.list_transcripts(recording_id),
        }

    @application.post(
        "/api/recordings/{recording_id}/regenerate",
        response_model=TranscriptRead,
        status_code=201,
        responses={
            200: {"model": TranscriptRead},
            409: {"description": "Idempotency key conflict"},
        },
        tags=["transcripts"],
    )
    def regenerate_recording(
        recording_id: str,
        request: RegenerateRequest,
        idempotency_key: Annotated[
            str,
            Header(
                alias="Idempotency-Key", min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$"
            ),
        ],
    ):
        """@graphcontext CAP-REGENERATE INV-LANGUAGE INV-PURPOSE INV-IDEMPOTENCY"""
        result, replayed = regenerate_transcript(
            store, recording_id, idempotency_key, request.style
        )
        response = TranscriptRead.model_validate(result)
        return JSONResponse(
            status_code=200 if replayed else 201, content=response.model_dump(mode="json")
        )

    return application


app = create_app()
