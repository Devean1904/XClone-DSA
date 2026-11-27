# XClone-DSA

An X (Twitter) clone built to demonstrate **Data Structures & Algorithms (Queue, Stack, Trie, AVL Tree, Graph)** in a real, locally-hosted full-stack application, paired with a **live Desktop Tracer GUI** that visualizes backend execution, source file locations, and time complexities in real time.

---

## Architecture & DSA Mapping

| Feature | Data Structure | Role |
|---|---|---|
| **Tweet Pipeline & Home Timeline** | **Queue (FIFO)** | `ingest_q` → `fanout_q` → `index_q` → `trending_q`, plus bounded per-user timeline queues (cap 800) & celebrity fan-in merge |
| **Direct Messages (Chat)** | **Queue (FIFO)** | Per-conversation FIFO message queues persisted in SQLite (`messages` table) |
| **Request Frames, Navigation & Undo** | **Stack (LIFO)** | Backend request trace frame stack, Flutter Navigator stack, and client-side Compose Undo stack |
| **Search & Autocomplete** | **Trie (Prefix Tree)** | $O(L)$ prefix lookup and posting list retrieval for tweets/hashtags + live user handle search |
| **Trending Topics** | **AVL Tree** | Self-balancing BST ($LL, RR, LR, RL$ rotations) for $O(\log N + K)$ Top-K topic scoring |
| **Follows & Who-To-Follow** | **Directed Graph** | Adjacency lists (`out`/`in` degrees) and 2-hop BFS mutual-friend recommendations |

---

## Tech Stack

- **Backend:** Python 3.11+, FastAPI, Uvicorn, SQLite, WebSockets (`/trace`)
- **Frontend (Android & Web):** Flutter / Dart (`src/mobile`)
- **Live Tracer GUI:** Python Tkinter (`src/tracer_gui`)
- **C++ Reference:** C++17 header mirrors (`cpp_reference/`)

---

## Quick Start

See **[SERVER_START.md](SERVER_START.md)** for all commands to start the Server, Web App, Tracer GUI, and Android/Phone builds, or double-click **`RUN_ALL.bat`** on Windows.

### 1. Install Backend Dependencies
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Everything (Windows)
```powershell
# Start Server (PC + Emulator + Phone on 0.0.0.0:4000)
.\.venv\Scripts\uvicorn.exe src.server.main:app --host 0.0.0.0 --port 4000

# Start Web App (http://localhost:8080)
.\.venv\Scripts\python.exe -m http.server 8080 --directory src\mobile\build\web

# Start Live DSA Tracer GUI
.\.venv\Scripts\python.exe src\tracer_gui\console.py
```

---

## Repository Structure

```text
├── README.md
├── SERVER_START.md          # Server, Web, Tracer & APK commands
├── RUN_ALL.bat              # One-click Windows launcher
├── LICENSE
├── requirements.txt
├── scripts/
│   ├── seed.py              # Optional demo data seeder
│   └── start_server.ps1     # Server + adb reverse + LAN IP helper
├── src/
│   ├── core_dsa/            # Instrumented Queue, Stack, Trie, AVL, Graph + TraceEmitter
│   ├── server/              # FastAPI routes, services, async workers, SQLite migrations
│   ├── tracer_gui/          # Tkinter 4-pane live DSA visualizer
│   └── mobile/              # Flutter app (Android APK + Web)
├── cpp_reference/           # Standalone C++17 DSA mirrors
└── tests/                   # Pytest suite (DSA, API, Trace)
```

---

## Running Tests

```powershell
# Backend & DSA unit/API tests
.\.venv\Scripts\python.exe -m pytest -q

# Flutter analyze & widget/unit tests
cd src\mobile
flutter analyze
flutter test
```

---

## License

MIT License — see [LICENSE](LICENSE).
