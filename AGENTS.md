# AGENTS.md — AI Agent Entry Point

**Read this file first.** Any AI coding agent working in this repository MUST follow this document.

## Project Snapshot

- **Name:** XClone-DSA (X/Twitter clone demonstrating Queue, Stack, Tree, Graph)
- **Version:** 0.1.0-planning
- **Phase:** Pre-implementation — documentation only; **no source code exists yet**
- **Stack:** Flutter (Android first, then web) · Python FastAPI · SQLite · Tkinter Tracer
- **Root:** `E:\College\DSA 2`

## Mandatory Read Order (before writing any code)

1. [`PROJECT_STATE.md`](PROJECT_STATE.md) — verified state; never trust memory over this file
2. [`NEXT_TASK.md`](NEXT_TASK.md) — the single next task with acceptance criteria
3. [`docs/06_DEVELOPMENT/TASK_TRACKER.md`](docs/06_DEVELOPMENT/TASK_TRACKER.md) — full task list and dependencies
4. [`docs/02_ARCHITECTURE/SYSTEM_ARCHITECTURE.md`](docs/02_ARCHITECTURE/SYSTEM_ARCHITECTURE.md)
5. [`docs/05_TECHNICAL/CODING_STANDARDS.md`](docs/05_TECHNICAL/CODING_STANDARDS.md)
6. [`docs/09_AI_CONTINUITY/AI_DEVELOPMENT_RULES.md`](docs/09_AI_CONTINUITY/AI_DEVELOPMENT_RULES.md)

## Hard Rules

1. **Never rewrite working code.** Extend; do not refactor for style during feature work.
2. **Never mark a task complete without running its verification** (tests, build, or manual check) and recording the result in `PROJECT_STATE.md`.
3. **Never invent features.** If a requirement is unclear, mark it PENDING in the relevant doc and ask.
4. **Preserve the four-DSA story.** Every new backend feature must map to Queue, Stack, Tree, or Graph (see `FEATURE_MATRIX.md`) and emit trace events via `TraceEmitter`.
5. **Android first.** Do not start the web port (Phase 9) until Phase 6 acceptance passes.
6. **Traceability.** New requirements get new IDs (`FR-xxx`); link them to tasks and tests.
7. **Update docs after every meaningful milestone:** `PROJECT_STATE.md`, `CHANGELOG.md`, `FEATURE_STATUS.md`, `NEXT_TASK.md`.
8. **No secrets** in any file. Local JWT secret lives in `.env` (gitignored), never committed.
9. **Language split:** backend/tracer = Python 3.11+; mobile/web = Dart/Flutter; `cpp_reference/` = C++17 (study only, not wired).

## Directory Map for Agents

| Path | Purpose | Safe to edit? |
|------|---------|---------------|
| `src/server/` | FastAPI app, routes, services, workers | Yes (Phase 2+) |
| `src/core_dsa/` | The five instrumented structures | Yes (Phase 1+) |
| `src/tracer_gui/` | Tkinter Program 2 | Yes (Phase 7+) |
| `src/mobile/` | Flutter app | Yes (Phase 6+) |
| `tests/` | pytest + Flutter tests | Yes |
| `docs/` | This knowledge base | Yes — keep consistent |
| `cpp_reference/` | C++ mirrors for viva | Yes |
| Root continuity files | State/handover/next task | Yes — always update together |

## Definition of Done (any task)

- [ ] Code implemented per specs in linked docs
- [ ] Tests added/updated and passing (`pytest`, `flutter test` as applicable)
- [ ] Trace events still emitted for touched DSA operations
- [ ] `TASK_TRACKER.md` status updated
- [ ] `PROJECT_STATE.md`, `CHANGELOG.md`, `FEATURE_STATUS.md`, `NEXT_TASK.md` refreshed
- [ ] No secrets committed; `git status` clean except intended changes

## Session Handover Protocol

At end of session, update in this order: `NEXT_TASK.md` → `PROJECT_STATE.md` → `AI_HANDOVER.md` → `CHANGELOG.md`. Use the templates in `UNIVERSAL_AI_PROMPT.md` (Section: AI Session Handover Prompt).

## Emergency Facts

- Server port: **4000** (REST + WebSocket `/trace`)
- Timeline cap: **800** entries
- Celebrity fan-out threshold: **> 1000 followers** (skip push; fan-in at read)
- Emulator base URL: `http://10.0.2.2:4000`
- Cut order if behind schedule: notifications → DMs → who-to-follow polish (never cut the 10-step demo)
