# ADR.md — Architecture Decision Records

Format: context → decision → consequences. Status: Accepted unless noted.

---

## ADR-001: Local hosting only

- **Status:** Accepted  
- **Context:** Demo/defense on one PC; no budget; reliability matters more than reachability.  
- **Decision:** Run FastAPI on localhost:4000; devices reach via 10.0.2.2 / LAN IP / adb reverse. Docker optional for server only.  
- **Consequences:** Offline demo possible; no cloud scaling; firewall/LAN setup required (TROUBLESHOOTING.md).

## ADR-002: Flutter single codebase for Android then web

- **Status:** Accepted  
- **Context:** Requirement: Android first, then PC web; team knows limited stack.  
- **Decision:** Flutter/Dart for both clients; Phase 9 = `flutter build web` + CORS/config only.  
- **Consequences:** Near-zero UI rewrite; web upload quirks accepted risk; native Android/Kotlin rejected (double UI work).

## ADR-003: Self-implemented DSA (no Redis/NetworkX)

- **Status:** Accepted  
- **Context:** Educational goal — structures must be visible and traceable.  
- **Decision:** Write TQueue, TStack, Trie, AVL, Graph in Python with instrumentation.  
- **Consequences:** More code to maintain; perfect for Tracer and tests; not production-optimal (fine).

## ADR-004: SQLite as durable store

- **Status:** Accepted  
- **Context:** Single machine, zero ops, easy backup (file copy).  
- **Decision:** SQLite via stdlib `sqlite3`; schema in `docs/03_DATABASE`.  
- **Consequences:** No concurrent multi-writer scaling; mitigate with single connection + lock.

## ADR-005: In-process job queues + threads (not Celery/RabbitMQ)

- **Status:** Accepted  
- **Context:** Async pipeline must be *the* Queue demo; external brokers hide it.  
- **Decision:** Four worker threads consuming `TQueue` instances in the API process.  
- **Consequences:** Jobs lost on process crash (acceptable for demo); simpler ops; restart rebuilds from DB where possible.

## ADR-006: Snowflake-style time-sortable IDs

- **Status:** Accepted  
- **Context:** Timelines merge by ID order; pagination cursor; uniqueness without coordination.  
- **Decision:** 64-bit ID: timestamp_ms << 22 | worker_id << 12 | sequence (custom epoch 2026-01-01). Document layout in DATA_DICTIONARY.  
- **Consequences:** O(1) ordering property; cross-worker same-ms ties acceptable.

## ADR-007: Tkinter for Tracer GUI

- **Status:** Accepted  
- **Context:** Program 2 must be a desktop GUI with minimal install.  
- **Decision:** Tkinter + Canvas; websockets client. PyQt rejected (size), web dashboard rejected (brief asks GUI program).  
- **Consequences:** Less fancy visuals than Qt; sufficient for boxes/plates/nodes.

## ADR-008: Modular monolith (no microservices)

- **Status:** Accepted  
- **Context:** One PC, demo scale, team size 1–2.  
- **Decision:** Single FastAPI process; modules as packages.  
- **Consequences:** Simple deploy; vertical scaling only; fine per NFR (no horizontal scale req).

## ADR-009: JWT auth (HS256) with local secret

- **Status:** Accepted  
- **Context:** Stateless auth for app + Swagger testing.  
- **Decision:** PyJWT-compatible hand-rolled or `jose`/`pyjwt` in requirements; secret in `.env` (gitignored); default dev secret documented as non-production.  
- **Consequences:** Simple; rotation not needed for demo.

## ADR-010: Coarse lock per structure for thread safety

- **Status:** Accepted (v1)  
- **Context:** Workers + request threads touch same structures.  
- **Decision:** `threading.RLock` inside each TracedStructure public method (or single global DSA lock v1).  
- **Consequences:** Contention negligible at demo scale; revisit only if profiling shows lock wait (not expected).

## ADR-011: Unfollow does not purge timeline history

- **Status:** Accepted (v1)  
- **Context:** Real product keeps already-delivered tweets; purge adds complexity.  
- **Decision:** Unfollow removes edges only; already-fanned-out tweets remain until cap eviction.  
- **Consequences:** Simpler; document in USE_CASES UC-006.

## ADR-012: Celebrity threshold default = 1000 followers

- **Status:** Accepted (tunable)  
- **Context:** Fan-out O(F) vs read merge cost trade-off.  
- **Decision:** Constant `CELEBRITY_THRESHOLD = 1000` in config; authors above skip push.  
- **Consequences:** Measurable fan-in path in demo; constant adjustable without schema change.

## ADR-013: Trace schema versioning

- **Status:** Accepted  
- **Context:** Tracer and server must evolve.  
- **Decision:** Every event includes `"schema": 1`; breaking changes bump integer and Tracer accepts known versions only.  
- **Consequences:** Compatibility check on connect.

## ADR-014: Documentation-first with continuity files

- **Status:** Accepted  
- **Context:** AI/human handoff without context loss.  
- **Decision:** AGENTS.md entry protocol; PROJECT_STATE only verified facts; NEXT_TASK single task; audit per milestone.  
- **Consequences:** Slight doc overhead; prevents rewrites and false "done".

## ADR-015: cpp_reference as non-wired mirror

- **Status:** Accepted  
- **Context:** DSA course taught in C++; panel may ask C++.  
- **Decision:** Separate folder compiling with g++ -std=c++17; Tracer code pane shows C++ toggle text (static mapping), not compiled in runtime.  
- **Consequences:** Mirror can drift — mitigation: checklist item in TASK-014 to sync signatures.

## Decision log index

| ADR | Decision | Phase impact |
|-----|----------|--------------|
| 001 | Localhost hosting | 0, 8 |
| 002 | Flutter Android→web | 6, 9 |
| 003 | Self-written DSA | 1 |
| 004 | SQLite | 2 |
| 005 | In-process queues | 3 |
| 006 | Snowflake IDs | 3 |
| 007 | Tkinter Tracer | 7 |
| 008 | Monolith | all |
| 009 | JWT | 2 |
| 010 | Coarse locks | 3 |
| 011 | Unfollow keeps history | 3 |
| 012 | Celebrity=1000 | 3 |
| 013 | Trace schema v1 | 2, 7 |
| 014 | Docs-first continuity | all |
| 015 | C++ mirror | 10 |
