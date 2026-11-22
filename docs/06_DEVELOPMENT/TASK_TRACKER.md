# TASK_TRACKER.md — Task List and Dependencies

| Status: `TODO` · `DOING` · `DONE` · `BLOCKED`  
**Current: TASK-001…014 DONE (2026-11-22); TASK-015 F26–F28 DMs+Messages DONE; next = TASK-DEMO (DEMO_SCRIPT rehearsal).** Update this file every session.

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
| Status | **DONE (2026-11-22)** |
| Depends | TASK-001 |
| Deliverable | TracedStructure, TraceEmitter, TQueue, TStack, Trie, AVLTree, Graph + unit tests |
| Acceptance | TC-DSA-* all pass; one event per successful op |
| Est | 2–3 days |
| Tests | `tests/test_dsa/*` green |

### TASK-002b — C++ signature sync checklist (light)
| Note | Superseded by TASK-014 full `cpp_reference/` |
| Status | DONE (2026-11-22, via TASK-014) |

---

## Phase 2 — Server skeleton, auth, trace hub

### TASK-003 — FastAPI app + SQLite + migrations
| Status | **DONE (2026-11-22)** |
| Depends | TASK-001 |
| Deliverable | main.py, routes package, db init, 001_init.sql, /health extended |
| Acceptance | schema created; FK on; TC-DB-001 |

### TASK-004 — Auth + request frames + WS /trace hub
| Status | **DONE (2026-11-22)** |
| Depends | TASK-002, TASK-003 |
| Deliverable | signup/login, JWT, middleware frames, WS hub wiring TraceEmitter |
| Acceptance | TC-AUTH-*, TC-TRACE-001 |

---

## Phase 3 — Tweet pipeline, graph, timeline

### TASK-005 — Ingest pipeline + workers + snowflake IDs
| Status | **DONE (2026-11-22)** |
| Depends | TASK-004 |
| Deliverable | 4 worker threads, tweet POST 202, snowflake util |
| Acceptance | TC-TWEET-* |

### TASK-006 — Social graph + timeline + suggestions
| Status | **DONE (2026-11-22)** |
| Depends | TASK-005 |
| Deliverable | follow/unfollow, backfill, timeline peek+celebrity merge, suggestions BFS, profile degrees |
| Acceptance | AC-F04, AC-F05; TC-GRAPH-*, TC-TL-* |

---

## Phase 4 — Search + trending

### TASK-007 — Trie index worker + search/suggest + AVL trending
| Status | **DONE (2026-11-22)** |
| Depends | TASK-005 |
| Deliverable | IndexWorker full, GET /search /suggest /trending |
| Acceptance | AC-F06, AC-F08; TC-TRIE-*, TC-AVL-* |

---

## Phase 5 — Avatar

### TASK-008 — MediaService directory-tree upload
| Status | **DONE (2026-11-22)** |
| Depends | TASK-003 |
| Deliverable | POST /users/me/avatar, GET /uploads static, path walk trace |
| Acceptance | AC-F02-*; TC-MEDIA-* |

---

## Phase 6 — Android app

### TASK-009 — Flutter app screens + API client
| Status | **DONE (2026-11-22)** |
| Depends | TASK-004 |
| Deliverable | 9 screens, api_client, undo stack, models, base_url config |
| Acceptance | analyze clean; widget/unit tests green |

### TASK-010 — Android integration with full backend
| Status | **DONE (2026-11-22)** |
| Depends | TASK-006, TASK-007, TASK-008, TASK-009 |
| Deliverable | All FR-050 flows wired in Flutter |
| Acceptance | AC-F19-* (device E2E left to DEMO rehearsal); TC-AND-* |

---

## Phase 7 — Tracer GUI

### TASK-011 — Tkinter Program 2
| Status | **DONE (2026-11-22)** |
| Depends | TASK-002, TASK-004 |
| Deliverable | console.py, 4 panes, 5 draw modules, throttle, reconnect |
| Acceptance | TC-TRACE-002…005 unit; live pane soak = demo rehearsal |

---

## Phase 8 — Device + seed

### TASK-012 — On-device networking + seed data
| Status | **DONE (2026-11-22)** — seed + docs verified; physical phone pass = demo day |
| Depends | TASK-010, TASK-011 |
| Deliverable | seed.py, adb reverse/LAN docs, firewall notes |
| Acceptance | AC-F22-1 verified; AC-F21-2 documented (hardware-dependent) |

---

## Phase 9 — Web port

### TASK-013 — Flutter web + CORS
| Status | **DONE (2026-11-22)** |
| Depends | TASK-012 |
| Deliverable | flutter build web, CORSMiddleware allowlist, dart-define docs |
| Acceptance | build OK; CORS tests green; Chrome 10/10 = demo rehearsal |

---

## Phase 10 — Defense prep

### TASK-014 — cpp_reference + demo polish
| Status | **DONE (2026-11-22)** — GIF/screenshots optional leftover |
| Depends | TASK-013 |
| Deliverable | cpp files + g++ demo, DEMO_SCRIPT.md, README final, doc sync |
| Acceptance | AC-F23-1 verified (compile+run); AC-F24 script written |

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
| 2026-11-22 | TASK-001 bootstrap | DONE — toolchain + skeleton + /health + pytest |
| 2026-11-22 | TASK-002…014 (Phases 1–10) | DONE in one session — see git log per-phase commits; pytest 111; flutter 4 tests; seed 50/200/300; web build; g++ demo exit 0; DEMO_SCRIPT written |
| 2026-11-22 | TASK-015 — F26–F28 DMs (storage+API+UI) | DONE — migration 002, chat_svc, routes/chat.py, ChatState, MessagesScreen; E2E smoke user00→user01→user02; pytest 119; flutter analyze clean; flutter test 4 |
| _next_ | TASK-DEMO | 10-step rehearsal + TEST_PLAN sign-off |
