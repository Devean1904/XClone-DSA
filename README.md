# XClone-DSA — Master README

**Project:** X (Twitter) Clone powered by Queue / Stack / Tree / Graph, with a live DSA Tracer  
**Version:** 0.1.0  
**Status:** Implementation Phases 0–10 complete (code + docs); demo rehearsal remains  
**Documentation root:** `docs/`

## Purpose

Recreate the core of X (Twitter) as a working product where every major feature is backed by one of four data-structure families (Queue, Stack, Tree, Graph). A second desktop program (the **Tracer**) connects to the server and shows, in real time, which backend block runs at each interaction, why, which DSA it uses, and its complexity.

**Build order:** Android app first → then the same code as web.

## The Three Programs

| Program | Tech | Role |
|---------|------|------|
| 1a. Android app | Flutter/Dart (APK) | Primary client |
| 1b. Web app | Flutter Web (same code) | Chrome / static host |
| 1. Server | Python 3.11+ / FastAPI / SQLite | REST + DSA core + workers + `/trace` WS |
| 2. Tracer GUI | Python Tkinter | Live DSA visualization |
| 3. C++ reference | C++17 headers + `main.cpp` | Viva mirror (not wired) |

## Quick Start

```powershell
cd "E:\College\DSA 2"

# Terminal 1 — server + seed
.\.venv\Scripts\python.exe scripts\seed.py --reset --users 50 --tweets 200
.\.venv\Scripts\uvicorn.exe src.server.main:app --port 4000

# Terminal 2 — Tracer (Program 2)
.\.venv\Scripts\python.exe src\tracer_gui\console.py
# Connect: ws://localhost:4000/trace

# Terminal 3 — Android emulator
cd src\mobile
$env:Path = "$env:Path;$env:LOCALAPPDATA\flutter\bin"
flutter run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000

# Web
flutter run -d chrome --dart-define=BASE_URL=http://localhost:4000
# or: flutter build web --dart-define=BASE_URL=http://localhost:4000
#     python -m http.server 8080 --directory build\web

# C++ reference (g++ from MSYS2: C:\msys64\mingw64\bin on PATH)
cd cpp_reference
g++ -std=c++17 -Wall -Wextra main.cpp -o demo.exe
.\demo.exe
```

Device networking: emulator → `http://10.0.2.2:4000`; USB phone → `adb reverse tcp:4000 tcp:4000` + `http://localhost:4000`; LAN phone → `http://<PC_IP>:4000` + firewall TCP 4000 (see `docs/08_DEPLOYMENT/TROUBLESHOOTING.md`).

**Seed login:** all seed users password `DemoPass123` (e.g. `user00`).

**Demo:** follow [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md) — 10 steps ≤10 min.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q          # 111+ expected green
cd src\mobile
flutter analyze && flutter test                  # clean + 4 tests
```

## Documentation Map

| Start here | File |
|------------|------|
| Exact current state | [`PROJECT_STATE.md`](PROJECT_STATE.md) |
| Exact next task | [`NEXT_TASK.md`](NEXT_TASK.md) |
| AI agent rules | [`AGENTS.md`](AGENTS.md) |
| Demo script | [`DEMO_SCRIPT.md`](DEMO_SCRIPT.md) |
| Index of all documents | [`DOCUMENTATION_INDEX.md`](DOCUMENTATION_INDEX.md) |
| Feature inventory | [`FEATURE_MATRIX.md`](FEATURE_MATRIX.md) |

Detailed documents live under `docs/01_PRODUCT` … `docs/09_AI_CONTINUITY`.

## Repository Layout

```
E:\College\DSA 2\
├── README.md · AGENTS.md · PROJECT_STATE.md · NEXT_TASK.md
├── DEMO_SCRIPT.md · CHANGELOG.md · FEATURE_MATRIX.md
├── docs/            requirements + architecture + testing + deployment
├── src/core_dsa/    instrumented Queue/Stack/Trie/AVL/Graph + emitter
├── src/server/      FastAPI routes/services/workers/db + reindex
├── src/tracer_gui/  Tkinter 4-pane Tracer (ws, throttle, draw)
├── src/mobile/      Flutter Android + web
├── scripts/         seed.py
├── cpp_reference/   C++17 mirrors + main.cpp demo
└── tests/           pytest (DSA/API/trace/seed/CORS)
```

## Requirements Traceability

- Functional: `FR-xxx` (`docs/01_PRODUCT/SRS.md`) · Tasks: `TASK-xxx` · Tests: `TC-xxx`
- Architecture decisions: `ADR-xxx` (`docs/02_ARCHITECTURE/ADR.md`)

## License / Confidentiality

Academic project. Contains no production secrets or credentials.
