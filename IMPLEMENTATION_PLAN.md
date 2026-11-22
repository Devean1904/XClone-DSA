# IMPLEMENTATION_PLAN.md — Full Build Roadmap

**Rule:** Android (Phase 6) before web port (Phase 9). Server DSA (Phases 1–5) before Android (app must have an API to call). Tracer (Phase 7) can overlap Phase 6.  
**Total estimate:** 20–24 focused working days (~3 weeks part-time).

## Phase overview

```mermaid
flowchart LR
  P0[Phase 0 Environment] --> P1[Phase 1 core_dsa]
  P1 --> P2[Phase 2 Server + Auth + WS hub]
  P2 --> P3[Phase 3 Tweet pipeline + Graph + Timeline]
  P3 --> P4[Phase 4 Trie search + AVL trending]
  P3 --> P5[Phase 5 Avatar tree upload]
  P4 --> P6[Phase 6 Android app Flutter]
  P5 --> P6
  P2 --> P7[Phase 7 Tracer GUI]
  P6 --> P7
  P6 --> P8[Phase 8 Device integration + seed]
  P7 --> P8
  P8 --> P9[Phase 9 Web port]
  P8 --> P10[Phase 10 Defense prep cpp_reference + demo]
  P9 --> P10
```

## Phase detail

| Phase | Days | Tasks | Deliverable | Acceptance |
|-------|------|-------|-------------|------------|
| **0 Environment** | 1 | TASK-001 | venv, Flutter SDK, skeleton, `/health` | pytest green; `flutter doctor` OK |
| **1 core_dsa** | 2–3 | TASK-002 | TQueue, TStack, Trie, AVL, Graph, TraceEmitter + pytest | All structure tests pass; events printed |
| **2 Server skeleton + auth** | 1–2 | TASK-003, TASK-004 | FastAPI routes, SQLite schema, JWT, `/trace` hub, frame middleware | Swagger signup/login works; frames appear |
| **3 Tweet + graph + timeline** | 3–4 | TASK-005, TASK-006 | Workers, follow, cap-800 timeline, celebrity merge | curl: A's tweet in B's feed; trace streams |
| **4 Search + trending** | 2 | TASK-007 | Trie index worker, suggest/search, AVL trending | Autocomplete O(len); rotation traced |
| **5 Avatar upload** | 1 | TASK-008 | MediaService directory sharding | File at `uploads/xx/yy/…`; path traced |
| **6 Android app** | 4–5 | TASK-009, TASK-010 | 9 Flutter screens, API client, undo stack, upload | Emulator completes 10-step demo |
| **7 Tracer GUI** | 3–4 | TASK-011 | Tkinter 4 panes, WS client, 5 drawings | Live animation during app use |
| **8 Device + seed** | 1 | TASK-012 | LAN/adb config, firewall, 50 users/200 tweets | Physical phone demo works |
| **9 Web port** | 1–2 | TASK-013 | `flutter build web`, CORS, web config | Chrome runs same demo script |
| **10 Defense prep** | 2 | TASK-014 | cpp_reference, DEMO_SCRIPT, README, GIF | 10-min rehearsal clean; `g++` builds demo |

## Milestones

| Milestone | Exit criteria | Target |
|-----------|---------------|--------|
| M1 — DSA engine ready | Phases 1–2 done; auth + trace hub live | Day 5 |
| M2 — Backend complete | Phases 3–5 done; curl demo of tweet pipeline | Day 11 |
| M3 — Android demo-able | Phase 6+8 done; 10-step script on emulator | Day 17 |
| M4 — Tracer live | Phase 7 done; panes animate during demo | Day 20 |
| M5 — Web + viva ready | Phases 9–10 done; ZIP + GIF + C++ demo | Day 24 |

## Priority rules

1. Critical path: 0 → 1 → 2 → 3 → 4/5 → 6 → 8 → 9.
2. Phase 7 (Tracer) starts as soon as TASK-002 emits events (can stub panes early).
3. Cut order when behind: F-25 notifications → F-26 DMs → F-27 separation screen.
4. Never cut: 10-step demo path (F-01…F-12, F-13…F-18, F-19, F-24).

## Dependency matrix (selected)

| Task | Depends on |
|------|------------|
| TASK-002 core_dsa | TASK-001 |
| TASK-003 server skeleton | TASK-001 |
| TASK-004 auth + trace hub | TASK-002, TASK-003 |
| TASK-005 tweet workers | TASK-002, TASK-003 |
| TASK-006 graph + timeline | TASK-005 |
| TASK-007 search + trending | TASK-005 |
| TASK-008 avatar | TASK-003 |
| TASK-009 Android screens | TASK-004 (API exists) |
| TASK-010 Android integration | TASK-009, TASK-006 |
| TASK-011 Tracer GUI | TASK-002 (events), TASK-004 (WS) |
| TASK-012 device + seed | TASK-010, TASK-011 |
| TASK-013 web port | TASK-012 |
| TASK-014 defense prep | TASK-013 (or parallel after M3) |

## Risk buffer

+2 days float before M5. Highest risks: emulator networking (mitigated: `10.0.2.2` / `adb reverse`), Tracer flood throttling (mitigated: 20 FPS cap), Flutter web upload (mitigated: early Phase 9 test).
