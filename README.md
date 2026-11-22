# XClone-DSA — Master README

**Project:** X (Twitter) Clone powered by Queue / Stack / Tree / Graph, with a live DSA Tracer  
**Version:** 0.2.0 (DM stretch: F-26…F-28, added 2026-11-22)  
**Status:** Implementation Phases 0–10 complete + stretch F-26…F-28 (DMs)  
**Documentation root:** `docs/`

## Purpose

Recreate the core of X (Twitter) as a working product where every major feature is backed by one of four data-structure families (Queue, Stack, Tree, Graph). DMs (F-26…F-28) are per-conversation FIFO queues + a Messages UI. A second desktop program (the **Tracer**) connects to the server and shows, in real time, which backend block runs at each interaction, why, which DSA it uses, and its complexity.

**Build order:** Android app first → then the same code as web.

## The Programs

| Program | Tech | Role |
|---------|------|------|
| Android app | Flutter/Dart (APK) | Primary client (Home, Messages, Search, Compose, Trending, Who-to-follow, Profile, Settings, Notifications) |
| Web app | Flutter Web (same code) | Chrome / static host |
| Server | Python 3.11+ / FastAPI / SQLite | REST + DSA core + workers + `/trace` WS |
| Tracer GUI | Python Tkinter | Live DSA visualization |
| C++ reference | C++17 headers + `main.cpp` | Viva mirror (not wired) |
| DM/Messages | API + Flutter | Per-conversation FIFO (FR-081–083) |

## Quick Start

```powershell
cd "E:\College\DSA 2"

# Server + seed
.\.venv\Scripts\python.exe scripts\seed.py --reset --users 50 --tweets 200
.\.venv\Scripts\uvicorn.exe src.server.main:app --port 4000

# Tracer (optional; connect ws://localhost:4000/trace)
.\.venv\Scripts\python.exe src\tracer_gui\console.py

# Android emulator
cd src\mobile
$env:Path = "$env:Path;$env:LOCALAPPDATA\flutter\bin"
flutter run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000

# Web (same code)
flutter run -d chrome --dart-define=BASE_URL=http://localhost:4000
flutter build web --dart-define=BASE_URL=http://localhost:4000

# C++ reference (g++ from MSYS2)
cd ..\cpp_reference
& "C:\msys64\mingw64\bin\g++.exe" -std=c++17 -Wall -Wextra main.cpp -o demo.exe
.\demo.exe
```

**Device networking:** emulator → `http://10.0.2.2:4000`; USB phone → `adb reverse tcp:4000 tcp:4000` + `http://localhost:4000`; LAN phone → `http://<PC_IP>:4000` + firewall TCP 4000.

**Seed login:** all seed users password `DemoPass123` (e.g. `user00`).

**Demo:** follow [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md) — 10 steps ≤10 min.

## DMs (F-26…F-28)

| ID | Feature | Status |
|----|---------|--------|
| F-26 | DM storage: `messages` table (SQLite `002_chat.sql`), `chat_svc` + `state.chat_queues` (per-conversation FIFO TQueue) | VERIFIED |
| F-27 | DM API: `GET /messages` (inbox), `GET /messages/{user_id}` (thread), `POST /messages/{user_id}` (send), `GET /search/users?q=` | VERIFIED |
| F-28 | Messages UI: `MessagesScreen` (inbox + unread badges), `ChatThreadScreen` (full thread + send form), drawer entry + bottom-nav tab | VERIFIED |

Test: `tests/test_api/test_chat.py` (TC-CHAT-001…009), E2E smoke: user00 → user01 (send, reply, inbox, thread).

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q          # 119+ expected green
cd src\mobile
flutter analyze && flutter test                  # clean + 4 tests
```

## Repository Layout

```
E:\College\DSA 2\
├── README.md · AGENTS.md · PROJECT_STATE.md · NEXT_TASK.md
├── DEMO_SCRIPT.md · CHANGELOG.md · FEATURE_MATRIX.md
├── docs/                          requirements + architecture + testing + deployment
├── src/core_dsa/                  instrumented Queue/Stack/Trie/AVL/Graph + emitter
├── src/server/                    FastAPI routes/services/workers/db + reindex + chat_svc
├── src/tracer_gui/                Tkinter 4-pane Tracer (ws, throttle, draw)
├── src/mobile/                    Flutter Android + web (Messages UI F-26…F-28)
├── scripts/                       seed.py
├── cpp_reference/                 C++17 mirrors + main.cpp demo
└── tests/                         pytest (DSA/API/trace/seed/CORS + TC-CHAT-001…009)
```

## Requirements Traceability

- Functional: `FR-xxx` (`docs/01_PRODUCT/SRS.md`) · Tasks: `TASK-xxx` · Tests: `TC-xxx`
- Architecture decisions: `ADR-xxx` (`docs/02_ARCHITECTURE/ADR.md`)
- Product vision: `docs/01_PRODUCT/BRD.md`, `SRS.md`

## License / Confidentiality

Academic project. Contains no production secrets or credentials.
