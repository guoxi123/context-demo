CREATE TABLE IF NOT EXISTS recordings (
    id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    language TEXT NOT NULL CHECK (language IN ('zh-CN', 'en-US')),
    purpose TEXT NOT NULL CHECK (purpose IN ('meeting', 'interview')),
    sample_text TEXT NOT NULL,
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS transcripts (
    id TEXT PRIMARY KEY,
    recording_id TEXT NOT NULL REFERENCES recordings(id),
    version INTEGER NOT NULL CHECK (version > 0),
    language TEXT NOT NULL,
    purpose TEXT NOT NULL,
    style TEXT NOT NULL,
    text TEXT NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE (recording_id, version)
);
CREATE TABLE IF NOT EXISTS idempotency_requests (
    recording_id TEXT NOT NULL REFERENCES recordings(id),
    request_key TEXT NOT NULL,
    request_hash TEXT NOT NULL,
    response_json TEXT NOT NULL,
    PRIMARY KEY (recording_id, request_key)
);
