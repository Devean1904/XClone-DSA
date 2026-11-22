# NEXT_TASK.md — Exact Next Development Task

> Update this file at the end of every session. One task only. No ambiguity.

## Current next task

| Field | Value |
|-------|-------|
| Task ID | **TASK-002** |
| Phase | 1 — core_dsa |
| Title | Instrumented data structures (Queue, Stack, Trie, AVL, Graph) + TraceEmitter |
| Status | **TODO** |
| Depends on | TASK-001 (DONE 2026-11-22) |
| Est. effort | 2–3 days |
| Assigned to | Next agent / developer |

## Objective

Implement the five instrumented structures and the trace emitter in `src/core_dsa/`, with unit tests for every public method. Every successful structure operation must emit exactly one trace event.

## Preconditions

- TASK-001 acceptance passed: `.venv` with deps, `pytest` green, `/health` 200 (see `PROJECT_STATE.md`).

## Step-by-step instructions

1. **Read first:** `docs/02_ARCHITECTURE/MODULE_SPECIFICATIONS.md` §1–6 (exact APIs), `docs/02_ARCHITECTURE/COMPONENT_DESIGN.md` §1 (class shapes), `docs/07_TESTING/TEST_CASES.md` TC-DSA-* (test matrix), `docs/05_TECHNICAL/CODING_STANDARDS.md`.
2. **`src/core_dsa/emitter.py`** — `TraceEvent` (dataclass: id, ts, structure, op, best, avg, worst, extra) + `TraceEmitter` with `emit(event)` (never raises to caller; errors logged), `set_websocket_sender(fn)`, `ring() -> list` (cap **1000**, oldest dropped). **stdlib only** — no fastapi/sqlite imports.
3. **`src/core_dsa/base.py`** — `TracedStructure(ABC)`: `__init__(name, emitter)`; `_op(op, best, avg, worst, **extra)` called **exactly once after each successful public op**; `snapshot() -> dict` read-only and JSON-serializable; `threading.RLock` per structure (ADR-013).
4. **`src/core_dsa/queue.py` — TQueue:** `enqueue(item, *, evict_if_full=None)`, `dequeue()` (raises `EmptyQueue` on empty), `peek()`, `__len__`. `evict_if_full` drops oldest when cap exceeded (timeline cap 800).
5. **`src/core_dsa/stack.py` — TStack:** `push`, `pop()` (raises `EmptyStack` on empty), `peek`, `__len__`.
6. **`src/core_dsa/trie.py` — Trie:** `insert(word, payload_id)`, `search(word) -> bool`, `prefix_search(prefix, limit=10) -> list[str]`, `postings(prefix) -> list[int]`. Case-fold keys; postings deduped, cap 1000 ids/node with FIFO trim.
7. **`src/core_dsa/avl.py` — AVLTree:** `upsert(key, score)`, `top_k(k)`, `get(key)`, `height()`. AVL invariant holds after **every** public op — test all four rotation cases (LL/RR/LR/RL).
8. **`src/core_dsa/graph.py` — Graph:** `add_vertex`, `add_edge(u,v)` (stored both directions), `remove_edge`, `neighbors(u)` (stable order), `in_neighbors(u)`, `degree(u)`, `bfs_depth(u, max_depth=2)`, `common_neighbors(u,v)`.
9. **Tests** under `tests/test_dsa/`: one file per structure (`test_queue.py`, `test_stack.py`, `test_trie.py`, `test_avl.py`, `test_graph.py`) + `test_emitter.py` covering every TC-DSA-Q/S/T/A/G-* and TC-TRACE-001. Assert: correct results, exceptions on empty ops, **exactly one event per successful op** (inspect `emitter.ring()`), `snapshot()` JSON-safe.
10. **Run checks:** `pytest -q` all green; `uvicorn src.server.main:app --port 4000` still serves `/health` 200.
11. **Git:** `git add -A && git commit -m "feat(core_dsa): traced structures + emitter (TASK-002)"` (repo already `git init`ed).
12. **Update continuity docs** (AGENTS.md protocol): `TASK_TRACKER.md` → DONE, `PROJECT_STATE.md`, `CHANGELOG.md`, `FEATURE_STATUS.md`, `AI_HANDOVER.md`, and this file → **TASK-003**.

## Acceptance criteria

- [ ] All five structures + `TracedStructure` + `TraceEmitter` implemented per MODULE_SPECIFICATIONS §1–6
- [ ] Every public op emits exactly one trace event; emitter ring capped at 1000, never raises to caller
- [ ] `core_dsa` imports only stdlib (no fastapi/sqlite) — enforced by review
- [ ] `pytest -q` green with TC-DSA-* and TC-TRACE-001 coverage (≥ 40 tests expected)
- [ ] `GET /health` still 200; `flutter analyze` untouched/clean
- [ ] `TASK_TRACKER.md` TASK-002 → DONE; `PROJECT_STATE.md`, `CHANGELOG.md`, `FEATURE_STATUS.md`, `AI_HANDOVER.md` refreshed
- [ ] This file updated to **TASK-003**

## Out of scope for this task

- FastAPI routes, auth, SQLite, workers, Flutter screens, Tracer GUI
- Any Phase 2+ feature code

## TASK-003 preview (next after this)

**Phase 2 — FastAPI app + SQLite + migrations:** `src/server/db/` (connection, `001_init.sql`, FK on), config/errors/ids modules, `/health` extended, TC-DB-001 (see `docs/06_DEVELOPMENT/TASK_TRACKER.md`).

## If blocked

Record the blocker in `PROJECT_STATE.md` → Current blockers, and stop. Do not skip ahead to Phase 6/9.
