"""SQLite persistence with atomic idempotency. See ADR-001 and SCAR-RETRY."""

import hashlib
import json
import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from typing import Any
from uuid import uuid4

from .errors import DomainError
from .models import RecordingCreate, Style
from .provider import render_transcript


class TranscriptStore:
    def __init__(self, path: Path) -> None:
        self.path = path

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys=ON")
        return connection

    @contextmanager
    def reading(self) -> Iterator[sqlite3.Connection]:
        connection = self.connect()
        try:
            yield connection
        finally:
            connection.close()

    @contextmanager
    def writing(self) -> Iterator[sqlite3.Connection]:
        with self.reading() as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                yield connection
                connection.commit()
            except Exception:
                connection.rollback()
                raise

    def initialize(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.reading() as connection:
            connection.executescript(Path(__file__).with_name("schema.sql").read_text())
        seed = json.loads((Path(__file__).parent / "fixtures" / "recordings.json").read_text())
        with self.writing() as connection:
            for recording in seed:
                connection.execute(
                    "INSERT OR IGNORE INTO recordings VALUES (:id,:title,:language,:purpose,"
                    ":sample_text,:created_at)",
                    recording,
                )

    def list_recordings(self) -> list[dict[str, Any]]:
        with self.reading() as connection:
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT * FROM recordings ORDER BY created_at DESC, id"
                )
            ]

    def get_recording(self, recording_id: str) -> dict[str, Any]:
        with self.reading() as connection:
            row = connection.execute(
                "SELECT * FROM recordings WHERE id=?", (recording_id,)
            ).fetchone()
        if row is None:
            raise DomainError("RECORDING_NOT_FOUND", "录音不存在。")
        return dict(row)

    def create_recording(self, request: RecordingCreate) -> dict[str, Any]:
        recording = dict(
            request.model_dump(), id="rec-" + uuid4().hex, created_at=datetime.now(UTC).isoformat()
        )
        with self.writing() as connection:
            connection.execute(
                "INSERT INTO recordings VALUES (:id,:title,:language,:purpose,"
                ":sample_text,:created_at)",
                recording,
            )
        return recording

    def list_transcripts(self, recording_id: str) -> list[dict[str, Any]]:
        self.get_recording(recording_id)
        with self.reading() as connection:
            return [
                dict(row)
                for row in connection.execute(
                    "SELECT * FROM transcripts WHERE recording_id=? ORDER BY version DESC",
                    (recording_id,),
                )
            ]

    def regenerate(
        self, recording_id: str, request_key: str, style: Style
    ) -> tuple[dict[str, Any], bool]:
        """@graphcontext INV-LANGUAGE INV-PURPOSE INV-IDEMPOTENCY VAL-RETRY

        The source recording, version insert and idempotency receipt share one transaction.
        """
        request_hash = hashlib.sha256(
            json.dumps({"style": style}, sort_keys=True).encode()
        ).hexdigest()
        with self.writing() as connection:
            recording = connection.execute(
                "SELECT * FROM recordings WHERE id=?", (recording_id,)
            ).fetchone()
            if recording is None:
                raise DomainError("RECORDING_NOT_FOUND", "录音不存在。")
            existing = connection.execute(
                "SELECT * FROM idempotency_requests WHERE recording_id=? AND request_key=?",
                (recording_id, request_key),
            ).fetchone()
            if existing:
                if existing["request_hash"] != request_hash:
                    raise DomainError("IDEMPOTENCY_CONFLICT", "同一幂等键不能对应不同请求。", 409)
                return json.loads(existing["response_json"]), True
            version = connection.execute(
                "SELECT COALESCE(MAX(version),0)+1 FROM transcripts WHERE recording_id=?",
                (recording_id,),
            ).fetchone()[0]
            transcript = dict(
                id="tr-" + uuid4().hex,
                recording_id=recording_id,
                version=version,
                language=recording["language"],
                purpose=recording["purpose"],
                style=style,
                text=render_transcript(recording["sample_text"], style),
                created_at=datetime.now(UTC).isoformat(),
            )
            connection.execute(
                "INSERT INTO transcripts VALUES (:id,:recording_id,:version,:language,:purpose,"
                ":style,:text,:created_at)",
                transcript,
            )
            connection.execute(
                "INSERT INTO idempotency_requests VALUES (?,?,?,?)",
                (recording_id, request_key, request_hash, json.dumps(transcript)),
            )
            return transcript, False
