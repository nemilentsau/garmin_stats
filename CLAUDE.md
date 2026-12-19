# Project Rules

## Tooling & Commands
- **Python**: `uv` only (never bare `pip`). Single venv at `backend/.venv`, Python 3.14.
- **Backend**: `cd backend && uv run uvicorn app.main:app --reload`
- **Frontend**: `cd frontend && npm run dev`
- **Tests**: `cd backend && uv run pytest tests/ -v`
- **Lint**: `cd backend && uv run ruff check` (checks both `app/` and `tests/`)
- **Type check**: `cd backend && uv run pyright app/ tests/`
- **API types**: `bash scripts/generate-api-types.sh` (run after backend model/route changes)
- **Validation scope rules**:
  - **Python files changed**: run backend lint + type check + tests. Iterate until all pass — 0 errors, no exceptions.
  - **Frontend/TypeScript-only changes**: run `cd frontend && npm run check` (and fix all errors).
  - **If backend API schema changed**: regenerate API types, commit updated `frontend/src/lib/api-types.ts`, then run `npm run check`.

## Visual Verification (non-negotiable)
- **All UX/frontend changes MUST be visually examined** using browser MCP tools (screenshot, read_page) before considering work complete.
- Take screenshots of every page/component modified and verify the result looks correct and is usable.
- This is a desktop web app today, not a mobile app. Default visual verification is the normal desktop browser viewport; do not run mobile breakpoints, touch-target audits, or mobile screenshots unless the task explicitly targets responsive/mobile behavior.
- Never ship frontend changes based solely on code review — always confirm visually in the running app.

## Key Constraints
- API types flow: Pydantic models/routes → OpenAPI → generated TypeScript.
- Never hand-write `frontend/src/lib/api-types.ts`; always regenerate via script after backend schema changes.
- Period-level stats come from raw readings, never from averaging daily aggregates.
- **Display units are US imperial** (user rule, 2026-07-11): distance in miles, pace in min/mi, elevation in feet, temperature in °F — matching the user's Garmin Connect profile. Never display km or min/km. Storage and canonical contracts stay FIT-native metric; the backend read layer converts and serves display-ready imperial fields. Garmin-style exceptions stay metric: stride length (m), vertical oscillation (cm), ground contact time (ms).
- Frontend is display-only: zero statistical computation. All stats, aggregations, derived values, and data transformations (moving averages, smoothing, etc.) come from the backend API. Never compute these in the frontend.
- Experiment exposures are explicit `experiment_id + date` records, not card-level records. Record whether the experiment protocol's prescribed daily dose/frequency was satisfied across every required session or component for that date.
- Never reduce an experiment day to a "best component status" or treat multiple same-day sessions as ambiguity. Multiple same-day sessions are expected when the intervention dose requires them.
- **Timestamps are local time** (invariant): FIT stores UTC; the parser shifts all timestamps to local at ingest, and `utc_offset_hours` carries the offset for display. New timestamp fields must be shifted at ingest — parser internals are owned by the `garmin-data` skill; data topology and the re-ingest command live in `docs/reference/data-and-ingest.md`.
- **Watcher/startup/ingest changes must prove no-op behavior**: if you touch startup ingest, archive extraction, watcher logic, cache invalidation, or data-root resolution, tests must cover `missing`, `already in sync`, and `stale/changed` states, including an idempotence case where a second run with no file changes does no work. After those changes, do a real local smoke check against the actual data tree before considering the task done.
- **Import is the only content ingress.** Experiment and training content enters the app exclusively by importing/uploading an authored bundle. Never write generators, translators, seeders, or "derived" bundle artifacts — not even as a temporary bridge. The app adapts to new schemas (currently v3: `docs/training/artifact-schema-v3.md`); schemas are never flattened into older engine formats. Checked-in authored programs are source artifacts, not proof that a program is active in the runtime database. Training fixtures belong under `backend/tests/fixtures/training/`.

## Where Things Live (map)
This file holds durable rules, setup, and pointers — not current-state facts. For detail, go to the one authoritative doc:
- **Code map** — domains, dependency layering, boundaries, route inventory: `docs/ARCHITECTURE.md`
- **Data sources, ingest, sync, config paths**: `docs/reference/data-and-ingest.md`
- **How shipped features work** (recovery dashboard, HRV tab, …): `docs/reference/`
- **Training system canon** (entry point, P1–P13 principles, v3 schema, roadmap, authored programs): `docs/training/`
- **Specs for unbuilt work**: `docs/future/`
- **Doc index / question router**: `docs/README.md`
- **Code conventions** (app/utils promotion rule, slice boundaries, frontend, doc style): `docs/reference/code-conventions.md`
- **Route inventory** (generated): `docs/reference/routes.md` — regenerate via `scripts/generate_routes_doc.py`
- **Where new helpers go**: default to the closest domain; promote to `app/utils/` only when all three hold — primitive-only signatures, no domain vocabulary in names, two-plus consumers exist (`docs/reference/code-conventions.md`).

## Code Documentation Style
Docstring/comment conventions (boundary-first, ownership, lifecycle, when to add class/function/test docstrings) live in `docs/reference/code-conventions.md`. Keep in-code docs current in the same change that moves the code.

## Project conventions

- Use the `garmin-data` skill in `.claude/skills/garmin-data/SKILL.md` when changing FIT parsing, debugging a decode, adding messages or upgrading the SDK. It includes the field dictionaries, verification and discovery commands.
- Start analysis from the question and check the source readings, observation window and missing data. Keep personal findings, plots and snapshots local. See `docs/NORTH_STAR.md` for the evidence rules.
- Reuse the app's typography and colors. Use tabular figures, align comparable values, preserve time gaps and label units and smoothing windows. Check displayed values against their source.
- Test observable behavior across distinct cases, boundaries and failures. Include existing data when checking that a missing input leaves state intact.

## Keeping Docs Current

Each fact has exactly one authoritative home; every other mention links to it. Update the owning doc in the same PR/commit that changes the thing:
- **`docs/reference/data-and-ingest.md`**: data trees, ingest/sync, config paths, data commands
- **`backend/app/domains/<d>/CHARTER.md`**: that domain's boundary contract (Owns / does-not-own / imports / entrypoints) when the domain changes
- **`docs/reference/routes.md`**: regenerate via `scripts/generate_routes_doc.py` after route changes
- **`docs/ARCHITECTURE.md`**: the domain index + code map when a domain is added/removed or the dependency layering changes
- **`README.md`**: product overview, setup, high-level data-flow narrative — link to the detail, don't restate paths
- Skip updates for internal refactors or code-only changes

**CLAUDE.md acid test:** before adding a line here, ask "will this still be true after a normal refactor?" If it names a path, filename, or command a refactor would move, it belongs in the owning doc — not in this always-loaded file.

Docs hygiene rules:
- **Implementation plans and working specs are never committed to `docs/`.** Write them to the gitignored `.superpowers/` scratch area (or the session scratchpad); they are working artifacts, deleted with the work. Git history is the archive.
- `docs/` follows the taxonomy in `docs/README.md`: `training/` (training canon and authored programs) · `ARCHITECTURE.md` (code map) · `reference/` (how shipped things work) · `future/` (specs for unbuilt work) · `findings/`. A doc whose subject stops existing is deleted in the same change.
