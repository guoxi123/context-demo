# Recording API

FastAPI HTTP routes call `services.regenerate_transcript`, which delegates to `repository.TranscriptStore.regenerate`. SQLite uses one `BEGIN IMMEDIATE` transaction for reading source context, checking the scoped idempotency receipt, inserting a version, and saving the response.

From the repository root: `uv sync --project apps/api --frozen --python 3.12`, then `pnpm dev:api`. The API listens on 127.0.0.1:8012; `/docs` exposes Swagger UI. `pnpm test` uses temporary databases. The application database defaults to `.data/context-demo.sqlite3` in the root.

`POST /api/recordings/{recording_id}/regenerate` takes `{ "style": "verbatim" }` or `summary` and a required `Idempotency-Key`. First request returns 201, replay 200, conflicting payload 409, unknown recording 404, invalid input 422. Language and purpose are copied from the recording, not supplied by callers. The provider only returns synthetic sample text.

See [requirements](../../docs/requirements/transcription.md), [ADR-001](../../docs/adr/001-idempotency.md), and [validation](../../docs/validation/verification-plan.md). Run `pnpm contracts:export` when changing public models or routes.
