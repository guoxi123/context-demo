# Context Demo

[中文](README.md) · [GraphContext acceptance guide (Chinese)](docs/graphcontext/acceptance.md)

A GraphContext acceptance monorepo with a Next.js / TypeScript frontend, a Python / FastAPI backend, and SQLite persistence. The runnable flow is recording registration → transcript regeneration → history → idempotent retries. Recordings contain synthetic text and the provider returns deterministic examples; no external model or audio service is required.

The repository contains code, exported OpenAPI, requirements, ADRs, validation mappings, and synthetic incident evidence. Stable capability and rule IDs support checking capability, artifact, graph, and PR queue results.

## Run locally

Use Node.js 24, pnpm 12.5.1, Python 3.12, and uv 0.13.6.

```bash
git clone https://github.com/guoxi123/context-demo.git
cd context-demo
pnpm install --frozen-lockfile
uv sync --project apps/api --frozen --python 3.12
pnpm dev:api
# In another terminal, from the repository root:
pnpm dev:web
```

Open http://127.0.0.1:3012; API docs are at http://127.0.0.1:8012/docs. Data is stored at `.data/context-demo.sqlite3` relative to the repository root; delete that file to reset the demo. Set `CONTEXT_DEMO_DATABASE_PATH` to override it. The frontend server reads `BACKEND_URL`, defaulting to `http://127.0.0.1:8012`. Set environment variables explicitly in the shell; see [.env.example](.env.example).

Two recordings are seeded: a Chinese meeting and an English interview. Generate a transcript, then replay the previous request: its content, ID, and version remain identical. A new request creates the next version. Transcript language and purpose come from the original recording.

## Repository contents

| Path                                         | Content                                                 | GraphContext role                                              |
| -------------------------------------------- | ------------------------------------------------------- | -------------------------------------------------------------- |
| `apps/web/`                                  | Next.js workbench, same-origin proxy, contract consumer | Frontend artifacts and API consumer evidence                   |
| `apps/api/`                                  | FastAPI, service functions, SQLite, retry tests         | Python calls, API implementation, code anchors                 |
| `packages/contracts/openapi.json`            | Exported application OpenAPI                            | API artifacts and compatibility checks                         |
| `docs/requirements/`                         | Capability hierarchy, invariants, acceptance criteria   | `product_document` source                                      |
| `docs/adr/`                                  | Atomic idempotency and original-context decisions       | `decision_thread` source                                       |
| `docs/incidents/`, `fixtures/observability/` | Explicitly synthetic incident, alerts, logs             | Reviewed `incident_evidence` examples                          |
| `docs/validation/`                           | Rule criteria mapped to executable checks               | Validation constraint candidates                               |
| `fixtures/graphcontext/`                     | Source setup reference and expected objects/edges       | Acceptance oracle, separate from actual extraction/publication |

See [transcription requirements](docs/requirements/transcription.md). System baselines such as API compatibility are supplied by GraphContext / PR Gate; this repository supplies matching artifacts. Project rules must pass context-curation review and publication before becoming effective project context.

## Verify

```bash
pnpm typecheck
pnpm lint
pnpm format:check
pnpm test
pnpm build
```

Checks cover original language/purpose, identical retries, concurrent deduplication, 409 conflicts, restart recovery, frontend response parsing, OpenAPI consistency, and fixture references. Run `pnpm contracts:export` after API changes and `pnpm format` for formatting. Dependency installation sets up hooks scoped to this independent repository; commits run the first four checks.

## Connect GraphContext

In Add Source, select Code Repository / GitHub and use `https://github.com/guoxi123/context-demo`, branch `main`, with mixed code/document scope. Apply the paths in the [source configuration reference](fixtures/graphcontext/source-config.json), then review document profiles. The [acceptance guide](docs/graphcontext/acceptance.md) covers review, views, and queue expectations.

`main` is the runnable baseline. Three `codex/` branches and draft PRs demonstrate an optional field, a required-field rename, and a requirements-only change. They provide real GitHub events and diffs; actual gate outcomes depend on the implemented platform capabilities.

References: [Next.js](https://nextjs.org/docs/app/getting-started/installation), [FastAPI](https://fastapi.tiangolo.com/tutorial/).

This branch deliberately breaks the public transcript contract by renaming `language` to `source_language`, with the branch consumer and tests adapted. Recordings and database storage retain language. Baseline requirements remain unchanged: C-LANGUAGE-CONTRACT still promises the previous field. Passing branch tests cannot replace compatibility and product-context review. This draft PR is an acceptance fixture and should not be merged into main.
