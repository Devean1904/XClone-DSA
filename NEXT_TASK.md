# NEXT_TASK.md — Exact Next Development Task

> Update this file at the end of every session. One task only. No ambiguity.

## Current next task

| Field | Value |
|-------|-------|
| Task ID | **TASK-DEMO** (post-TASK-014) |
| Phase | 10 — Demo rehearsal |
| Title | Run DEMO_SCRIPT end-to-end and sign off TEST_PLAN |
| Status | **TODO** |
| Depends on | TASK-001…014 code complete (2026-11-22) |
| Est. effort | 0.5–1 day |
| Assigned to | Demo runner (ideally second person for AC-F24-1) |

## Objective

Execute the 10-step defense demo on at least one platform (emulator **or** Chrome) with Tracer connected, confirm every Tracer highlight, and complete the sign-off checklist in `docs/07_TESTING/TEST_PLAN.md` §8.

## Preconditions

- Server + seed + Tracer start commands in `README.md` / `DEMO_SCRIPT.md` work.
- `pytest -q` green (111+) and `flutter analyze/test` green.
- `cpp_reference/demo.exe` builds (or rebuild with `C:\msys64\mingw64\bin` on PATH).

## Step-by-step

1. Read [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md) setup + 10-step table.
2. Start server (`seed.py --reset` then uvicorn :4000), Tracer (`console.py`), app (`flutter run` emulator or chrome).
3. Walk steps 1–10; tick each row; note any miss in `KNOWN_BUGS.md` or fix immediately if S1.
4. Optional second platform (Chrome if phone/emulator used first).
5. Optional: physical phone with `adb reverse` (AC-F21-2).
6. Run `g++` demo once (AC-F23-1).
7. Update `TEST_PLAN.md` §8 checkboxes + sign-off line.
8. Update continuity: `PROJECT_STATE.md` (demo status), `CHANGELOG.md`, `FEATURE_STATUS.md` (F-24 → VERIFIED if 10/10), `AI_HANDOVER.md`; point this file at any leftover polish or “panel ready”.

## Acceptance criteria

- [ ] TC-E2E 10/10 on ≥1 platform (AC-F19-2 / AC-F20-2 / AC-F24-2)
- [ ] Tracer highlight observed for every step
- [ ] pytest + flutter still green after any demo-day fixes
- [ ] Continuity files updated; no secrets in `git status`

## Out of scope

- New features; stretch F-25…F-27 (notifications depth, DMs, degree UI)

## If blocked

Record in `PROJECT_STATE.md` → Current blockers (e.g. “no Chrome executable”, “phone not on Wi-Fi”) and use documented fallbacks in DEMO_SCRIPT emergency table.
