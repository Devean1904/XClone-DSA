# CHANGELOG.md

All notable changes to this project are documented here.  
Format: Keep a Changelog (adapted). Versions: SemVer.

## [0.1.0] — 2026-11-22 (Phases 1–10 implementation complete)

### Added
- **Phase 1 `core_dsa`:** TraceEmitter + TracedStructure + TQueue/TStack/Trie/AVLTree/Graph; unit tests.
- **Phase 2 server:** config/errors/security (PBKDF2+JWT), SQLite `001_init.sql`, TraceFrame middleware, auth/trace/timeline routes, WS `/trace` hub, lifespan workers.
- **Phase 3:** ingest→fanout→index→trending pipeline, graph/timeline/tweet services, social routes, snowflake IDs.
- **Phase 4:** Trie search/suggest + AVL trending endpoints.
- **Phase 5:** directory-tree avatar upload/serve with path_walk traces.
- **Phase 6 Flutter:** ApiClient, models, auth/feed/undo state, 9 screens, shared widgets; `material_ui` imports (SDK deprecates `flutter/material.dart`); 4 tests.
- **Phase 7 Tracer:** ThrottleScheduler (≤20 FPS) + RingBuffer(1000), TraceClient reconnect, log/code/canvas/complexity panes, pure draw modules for Queue/Stack/Trie/AVL/Graph; headless tests.
- **Phase 8:** `scripts/seed.py` (50 users, ≥200 tweets, follows; `--reset` idempotent; password `DemoPass123`), `src/server/reindex.py` boot rebuild, firewall + `adb reverse` docs.
- **Phase 9:** CORSMiddleware allowlist (`CORS_ORIGINS`), BaseUrl for avatars, `flutter build web`.
- **Phase 10:** `cpp_reference/` C++17 mirrors + `main.cpp` demo; `DEMO_SCRIPT.md` (10 steps); README rewrite; continuity docs synced.

### Verified (2026-11-22)
- `pytest -q` → **111 passed**
- `flutter analyze` → No issues; `flutter test` → **4 passed**
- `flutter build web` → `build/web`
- `seed.py --reset` → 50 users / 200 tweets / 300 follows + structure rebuild
- `g++ -std=c++17 -Wall -Wextra main.cpp -o demo.exe` + run → all 5 sections
- Tracer import smoke + draw/throttle/parse tests

### Changed
- `PROJECT_STATE.md`, `NEXT_TASK.md` (→ TASK-DEMO), `TASK_TRACKER.md` (001–014 DONE), `FEATURE_STATUS.md`, `AI_HANDOVER.md`, `README.md`.

### Known remaining (manual)
- Live 10-step TC-E2E on device/Chrome; Tracer WS soak; physical phone AC-F21; optional GIF/screenshots.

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
