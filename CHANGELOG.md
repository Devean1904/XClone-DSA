# CHANGELOG.md

All notable changes to this project are documented here.  
Format: Keep a Changelog (adapted). Versions: SemVer.

## [0.2.0] — 2026-11-22 (Stretch F-26…F-28: DMs)

### Added
- **F26 DMs (storage):** `002_chat.sql` (`messages` table, `schema_version=2`); `chat_svc.py` — `send`/`conversations`/`thread`/`search_users`; per-conversation FIFO TQueue in `state.chat_queues` (FR-081); `state.reset_state` clears queues.
- **F27 DM API:** `GET /messages` (inbox), `GET /messages/{user_id}` (thread), `POST /messages/{user_id}` (send; text ≤1000), `GET /search/users?q=`.
- **F28 Messages UI:** `ChatState`, `MessagesScreen` (inbox list + unread badges), `ChatThreadScreen` (full thread + send form), `main.dart` bottom nav + drawer entry.
- **Tests:** `tests/test_api/test_chat.py` (TC-CHAT-001…009); updated `test_health.py` (schema_version=2), `test_db.py`, `seed.py` (reset FK fix); `flutter analyze` clean; `flutter test` 4 passed.
- **C++ graph demo:** `graph.hpp.suggestions()` now uses `follow`/`unfollow` wrappers; `main.cpp` Graph section shows `suggestions(2)` with counts.

### Verified (2026-11-22)
- `pytest -q` → **119 passed**
- `flutter analyze` → No issues; `flutter test` → **4 passed**
- `seed.py --reset` → 50 users / 200 tweets / 300 follows + structure rebuild (FK-safe reset)
- `g++ -std=c++17 -Wall -Wextra main.cpp -o demo.exe` + run → all 5 sections print, Graph section shows suggestions

### Changed
- `PROJECT_STATE.md`, `FEATURE_STATUS.md` (F-26 VERIFIED, F-27 VERIFIED, F-28 VERIFIED, F-29 stretch, rollup 21), `TASK_TRACKER.md` (TASK-015 DONE), `README.md` (9 screens + DM row), `FEATURE_MATRIX.md` (F-26–F-28 VERIFIED), `SRS.md` (FR-081–083).

### Known remaining (manual)
- Live 10-step TC-E2E on device/Chrome; Tracer WS soak; physical phone AC-F21; optional GIF/screenshots; Notifications depth (F-25).

---

## [0.1.0-planning] — 2026-11-22 (Phase 0 executed)

### Added
- `.venv` (Python 3.14.7) and `requirements.txt` (fastapi, uvicorn[standard], python-multipart, websockets, pytest, httpx) — all installed.
- Flutter SDK 3.50.1 stable (Dart 3.14.0) at `%LOCALAPPDATA%\flutter`, added to user PATH; Android cmdline-tools installed under SDK 36.0.0, licenses accepted.
- Package skeleton per `DEVELOPMENT_GUIDE.md`: `src/core_dsa/`, `src/server/` (`main.py` + routes/services/workers), `src/tracer_gui/`, `src/mobile/` (Flutter, android+web), `tests/test_dsa|test_api|test_trace/`, `scripts/`, `cpp_reference/`, `assets/wireframes/`.
- `GET /health` endpoint in `src/server/main.py`; `tests/test_health.py`; root `conftest.py`; `.gitignore`.
- `python` launcher resolved on user PATH (`%LOCALAPPDATA%\Python\pythoncore-3.14-64`).

### Fixed
- Duplicate `adb` conflict in `flutter doctor` (removed winget `Google.PlatformTools`; SDK platform-tools retained).

### Verified (2026-11-22)
- `pytest` → 1 passed; `uvicorn ... --port 4000` → `GET /health` 200 `{"status":"ok"}`.
- `flutter analyze` (`src/mobile`) → No issues found; `flutter doctor` → Android toolchain [√].

### Changed
- `PROJECT_STATE.md`: Phase 0 COMPLETE → ready for Phase 1.
- `NEXT_TASK.md` → TASK-002; `TASK_TRACKER.md` TASK-001 → DONE; `ENVIRONMENT_CONFIGURATION.md` versions filled.

### Known non-blocking gaps
- Chrome missing (needed only for Phase 9); Visual Studio C++ components missing (Windows desktop out of scope).

---

## [0.1.0-planning] — 2026-11-20

### Added
- Full documentation package (50+ documents) under `docs/` and project root.
- Continuity system: `PROJECT_STATE.md`, `NEXT_TASK.md`, `AI_HANDOVER.md`, `AGENTS.md`.
- Master plan: `IMPLEMENTATION_PLAN.md` (Phases 0–10), `FEATURE_MATRIX.md`, `TASK_TRACKER.md`.
- Draft OpenAPI (`docs/05_TECHNICAL/API_DOCUMENTATION.yaml`), SQLite schema design, ADR set.
- `DOCUMENTATION_AUDIT.md` and `XClone-DSA_Documentation.zip` archive.
- Empty source skeleton folders: `src/`, `tests/`, `assets/`, `scripts/`, `.github/workflows/`.

### Notes
- No application code exists yet. Next: TASK-001 (Phase 0 environment setup).

### Added (same day, follow-up)
- `TEAM_WORK_DIVISION.md` — 4/3/2-person role charters, TASK-001…014 ownership, file-ownership matrix, parallel streams (mock API + tracer fixtures), handshakes, RACI, kickoff agenda.
- Word export: `TEAM_WORK_DIVISION.docx`.
- Documentation ZIP regenerated with these files.
