# Recording workbench

Next.js App Router and TypeScript. Run `pnpm dev:web` from the repository root after dependency installation and API startup; open 127.0.0.1:3012.

`TranscriptWorkbench` supports recording creation, selection, transcript generation, request replay, and history. `src/lib/api.ts` validates public responses, including required language and purpose. `src/app/api/[...path]/route.ts` forwards allowed recording paths to `BACKEND_URL` (default 127.0.0.1:8012), keeping browser requests same-origin.

`pnpm typecheck`, `pnpm lint`, `pnpm test`, and `pnpm build` check the consumer and build. The UI displays deterministic example transcripts; it does not upload audio or call external AI providers. See the root [README](../../README.md).
