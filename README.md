# XClone-DSA — Master README

**Project:** X (Twitter) Clone powered by Queue / Stack / Tree / Graph, with a live DSA Tracer  
**Version:** 0.1.0-planning  
**Status:** Documentation complete — implementation not started (Phase 0 pending)  
**Documentation root:** `docs/`

## Purpose

Recreate the core of X (Twitter) as a working product where every major feature is backed by one of four data-structure families (Queue, Stack, Tree, Graph). A second desktop program (the **Tracer**) connects to the server and shows, in real time, which backend block runs at each interaction, why, which DSA it uses, and its complexity.

**Build order (requirement):** Android app first → then port the same code to web for PCs.

## The Three Programs

| Program | Tech | Role |
|---------|------|------|
| 1a. Android app | Flutter/Dart (APK) | Primary client, built first |
| 1b. Web app | Flutter Web (same code) | Ported after Android works |
| 1. Server | Python 3.11+ / FastAPI / SQLite | REST API + DSA core + workers + `/trace` WebSocket |
| 2. Tracer GUI | Python Tkinter | Live visualization of server-side DSA |

## Quick Start (planned — not yet implemented)

```powershell
# Terminal 1 — server
cd E:\College\DSA 2
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.server.main:app --port 4000

# Terminal 2 — Tracer GUI (Program 2)
python src/tracer_gui/console.py

# Terminal 3 — Android (Phase 6+)
cd src/mobile
flutter run -d emulator

# Web port (Phase 9+)
flutter build web
```

Device networking: emulator → `http://10.0.2.2:4000`; physical phone → LAN IP or `adb reverse tcp:4000 tcp:4000`.

## Documentation Map

| Start here | File |
|------------|------|
| Index of all documents | [`DOCUMENTATION_INDEX.md`](DOCUMENTATION_INDEX.md) |
| Exact current state | [`PROJECT_STATE.md`](PROJECT_STATE.md) |
| Exact next task | [`NEXT_TASK.md`](NEXT_TASK.md) |
| AI agent rules | [`AGENTS.md`](AGENTS.md) |
| Full build order | [`IMPLEMENTATION_PLAN.md`](IMPLEMENTATION_PLAN.md) |
| Feature inventory | [`FEATURE_MATRIX.md`](FEATURE_MATRIX.md) |
| Audit of this package | [`DOCUMENTATION_AUDIT.md`](DOCUMENTATION_AUDIT.md) |

Detailed documents live under `docs/01_PRODUCT` … `docs/09_AI_CONTINUITY`.

## Repository Layout

```
E:\College\DSA 2\
├── README.md                  ← this file
├── AGENTS.md                  ← AI agent entry point
├── PROJECT_STATE.md           ← verified current state
├── AI_HANDOVER.md             ← session handover
├── NEXT_TASK.md               ← exact next development task
├── CHANGELOG.md
├── FEATURE_MATRIX.md
├── IMPLEMENTATION_PLAN.md
├── DOCUMENTATION_INDEX.md
├── DOCUMENTATION_AUDIT.md
├── UNIVERSAL_AI_PROMPT.md     ← init guide + universal/session prompts
├── docs/
│   ├── 01_PRODUCT/            PRD, BRD, SRS, flows, use cases, acceptance
│   ├── 02_ARCHITECTURE/       system, components, data flow, modules, ADR, integrations
│   ├── 03_DATABASE/           design, ER, dictionary, migrations
│   ├── 04_UI_UX/              UX spec, design system, screens, components
│   ├── 05_TECHNICAL/          stack, OpenAPI, security, standards, env, deps
│   ├── 06_DEVELOPMENT/        tasks, dev guide, git, feature status
│   ├── 07_TESTING/            strategy, cases, plan, bugs, performance
│   ├── 08_DEPLOYMENT/         build, deploy, CI/CD, monitoring, backup, troubleshoot
│   └── 09_AI_CONTINUITY/      AI development rules
├── src/                       (created in Phase 0 — empty until then)
├── tests/
├── assets/
├── scripts/
└── .github/workflows/
```

## Requirements Traceability

- Functional requirements: `FR-xxx` (see `docs/01_PRODUCT/SRS.md`)
- Non-functional: `NFR-xxx` (see `docs/01_PRODUCT/SRS.md`)
- Use cases: `UC-xxx` (`docs/01_PRODUCT/USE_CASES.md`)
- Architecture decisions: `ADR-xxx` (`docs/02_ARCHITECTURE/ADR.md`)
- Tasks: `TASK-xxx` (`docs/06_DEVELOPMENT/TASK_TRACKER.md`)
- Test cases: `TC-xxx` (`docs/07_TESTING/TEST_CASES.md`)

## License / Confidentiality

Academic project. Contains no production secrets or credentials.
