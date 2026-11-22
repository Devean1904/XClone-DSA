# TASK_TRACKER.md — Task List and Dependencies

Status: `TODO` · `DOING` · `DONE` · `BLOCKED`  
**Current: TASK-001 DONE (2026-11-22); next = TASK-002 (Phase 1).** Update this file every session.

---

## Phase 0 — Environment

### TASK-001 — Bootstrap toolchain and skeleton
| Field | Value |
|-------|-------|
| Status | **DONE (2026-11-22)** |
| Depends | none |
| FR/NFR | FR-070 (partial), env |
| Deliverable | venv, requirements, Flutter SDK, package skeleton, GET /health, pytest green |
| Acceptance | See NEXT_TASK.md checklist — all passed (see PROJECT_STATE.md verification log) |
| Est | 1 day |
| Tests | TC-HEALTH-001 → 1 passed |

---

## Phase 1 — core_dsa

### TASK-002 — Instrumented data structures
| Field | Value |
|-------|-------|
| Status | **TODO ← START HERE** |
| Depends | TASK-001 |
| Deliverable | TracedStructure, TraceEmitter, TQueue, TStack, Trie, AVLTree, Graph + unit tests |
| Acceptance | TC-DSA-* all pass; events visible in pytest capsys/log |
| Est | 2–3 days |

### TASK-002b — C++ signature sync checklist (light)
| Note | Create stub headers matching Python names (full cpp in TASK-014) |
| Status | TODO (optional early) |

---

## Phase 2 — Server skeleton, auth, trace hub

### TASK-003 — FastAPI app + SQLite + migrations
| Depends | TASK-001 |
| Deliverable | main.py, routes package, db init, 001_init.sql, /health extended |
| Acceptance | schema created; FK on; TC-DB-001 |
| Est | 1 day |

### TASK-004 — Auth + request frames + WS /trace hub
| Depends | TASK-002, TASK-003 |
| Deliverable | signup/login, JWT, middleware frames, WS hub wiring TraceEmitter |
| Acceptance | Swagger signup/login; frames on WS; TC-AUTH-*, TC-TRACE-001 |
| Est | 1 day |

---

## Phase 3 — Tweet pipeline, graph, timeline

### TASK-005 — Ingest pipeline + workers + snowflake IDs
| Depends | TASK-004 |
| Deliverable | 4 worker threads (index/trending can stub), tweet POST 202, snowflake util |
| Acceptance | curl tweet → row exists; queue events traced; TC-TWEET-* |
| Est | 1.5 days |

### TASK-006 — Social graph + timeline + suggestions
| Depends | TASK-005 |
| Deliverable | follow/unfollow, backfill, timeline peek+celebrity merge, suggestions BFS, profile degrees |
| Acceptance | AC-F04, AC-F05; TC-GRAPH-*, TC-TL-* |
| Est | 2 days |

---

## Phase 4 — Search + trending

### TASK-007 — Trie index worker + search/suggest + AVL trending
| Depends | TASK-005 |
| Deliverable | IndexWorker full, GET /search /suggest /trending, AVL upsert in pipeline |
| Acceptance | AC-F06, AC-F08; TC-TRIE-*, TC-AVL-* |
| Est | 2 days |

---

## Phase 5 — Avatar

### TASK-008 — MediaService directory-tree upload
| Depends | TASK-003 |
| Deliverable | POST /users/me/avatar, GET /uploads static, path walk trace |
| Acceptance | AC-F02-*; TC-MEDIA-* |
| Est | 1 day |

---

## Phase 6 — Android app

### TASK-009 — Flutter app screens + API client
| Depends | TASK-004 (auth API) |
| Deliverable | 9 screens, api_client, undo stack, models, JWT storage, base_url config |
| Acceptance | Emulator: signup→login→feed empty→compose→post visible after refresh |
| Est | 3 days |

### TASK-010 — Android integration with full backend
| Depends | TASK-006, TASK-007, TASK-008, TASK-009 |
| Deliverable | All FR-050 flows wired; 10-step script passes on emulator (without Tracer polish) |
| Acceptance | AC-F19-*; TC-AND-* |
| Est | 1.5 days |

---

## Phase 7 — Tracer GUI

### TASK-011 — Tkinter Program 2
| Depends | TASK-002 (events), TASK-004 (WS) |
| Deliverable | console.py, 4 panes, 5 draw modules, throttle, reconnect |
| Acceptance | AC-F13…F18; TC-TRACE-* |
| Est | 3–4 days |

---

## Phase 8 — Device + seed

### TASK-012 — On-device networking + seed data
| Depends | TASK-010, TASK-011 |
| Deliverable | seed.py, adb reverse/LAN docs filled, firewall notes, physical device pass |
| Acceptance | AC-F21, AC-F22; phone demo |
| Est | 1 day |

---

## Phase 9 — Web port

### TASK-013 — Flutter web + CORS
| Depends | TASK-012 |
| Deliverable | flutter build web, CORSMiddleware, dart-define docs, web upload path |
| Acceptance | AC-F20-*; TC-WEB-* |
| Est | 1–2 days |

---

## Phase 10 — Defense prep

### TASK-014 — cpp_reference + demo polish
| Depends | TASK-013 (or parallel after M3) |
| Deliverable | cpp files + g++ demo, DEMO_SCRIPT.md, README final, GIF/screenshots, doc sync |
| Acceptance | AC-F23, AC-F24; DOCUMENTATION_AUDIT re-run |
| Est | 2 days |

---

## Dependency graph (text)

```
001 → 002 → 004 → 005 → 006 → 010 → 012 → 013 → 014
001 → 003 ↗       ↘ 007 ↗       ↗
              002 → 004 → 011 ↗
              003 → 008 ↗
004 → 009 ↗
```

## Session log (append-only)

| Date | Task | Result |
|------|------|--------|
| 2026-11-20 | Documentation bootstrap | DONE (docs only) |
| 2026-11-22 | TASK-001 bootstrap | DONE — Python 3.14.7 + venv + deps; Flutter 3.50.1 + Android SDK 36.0.0; skeleton; `/health` 200; pytest 1 passed; flutter analyze clean; continuity docs updated |
| _next_ | TASK-002 | |
