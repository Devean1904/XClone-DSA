# SYSTEM_ARCHITECTURE.md — High-Level and Low-Level Architecture

| Field | Value |
|-------|-------|
| Project | XClone-DSA |
| Status | Baseline design (pre-implementation) |
| Related | COMPONENT_DESIGN, DATA_FLOW, ADR, TECH_STACK |

## 1. Architecture style

**Modular monolith server** (FastAPI) with **async worker threads** consuming in-process queues, plus **two clients** (Flutter Android/Web) and **one observer GUI** (Tkinter). Not microservices — single machine, demo scale (ADR-001, ADR-008).

## 2. Context diagram

```mermaid
flowchart TB
  subgraph Clients
    AND[Android app - Flutter]
    WEB[Web app - Flutter Web]
    TR[Tracer GUI - Tkinter]
  end
  subgraph Server["Server process - FastAPI :4000"]
    API[REST routes]
    SVC[Services]
    DSA[core_dsa instrumented structures]
    WK[Worker threads]
    WS[WebSocket /trace hub]
    DB[(SQLite)]
    FS[(uploads/ tree)]
  end
  AND -->|HTTPS-less HTTP localhost/LAN| API
  WEB -->|HTTP localhost| API
  API --> SVC
  SVC --> DSA
  SVC --> DB
  SVC --> FS
  WK --> DSA
  WK --> DB
  DSA -->|trace events| WS
  SVC -->|request frames| WS
  TR -->|WS subscribe| WS
```

## 3. Logical view (layers)

```
Presentation     Flutter screens (Android/Web)     Tkinter panes (Tracer)
Transport        REST JSON                         WebSocket /trace JSON
Application      routes → services                 event pump / reconnect
Domain           AuthService, TweetService, ...    TraceEmitter
Data structures  TQueue, TStack, Trie, AVL, Graph  (single source of DSA truth)
Persistence      SQLite (truth) + in-memory hot path (queues/trie/avl/graph rebuildable)
Filesystem       uploads/<a>/<b>/<id>.ext (directory Tree)
```

**Rule:** routes never touch structures directly; services do. Workers only touch structures + DB. Tracer never writes domain data.

## 4. Component inventory

| Component | Process | Language | Responsibility |
|-----------|---------|----------|----------------|
| `src/server/main.py` | API | Python | App factory, middleware (traceId + frame stack), CORS (web phase), WS endpoint |
| `src/server/routes/*` | API | Python | HTTP contracts only |
| `src/server/services/*` | API | Python | Business rules; call DSA + DB |
| `src/server/workers/*` | API (threads) | Python | FIFO job consumers: ingest, fanout, index, trending |
| `src/core_dsa/*` | API | Python | Five structures + TraceEmitter + TracedStructure base |
| `src/server/db/*` | API | Python | SQLite connection, schema, queries |
| `src/mobile/*` | Android/Web | Dart | UI + API client + local stacks |
| `src/tracer_gui/*` | Desktop | Python | 4-pane visualization |
| `cpp_reference/*` | — | C++17 | Study/viva mirrors |

## 5. Deployment view (local hosting)

```mermaid
flowchart LR
  subgraph PC["Demo PC - Windows"]
    UV[Uvicorn :4000 REST+WS]
    SQ[(x.db)]
    UP[(uploads/)]
    TG[Tracer GUI window]
    CH[Chrome - web build Phase 9]
  end
  subgraph Phone["Android emulator / device"]
    FL[Flutter app]
  end
  FL -->|10.0.2.2 or LAN IP or adb reverse| UV
  CH -->|localhost| UV
  TG -->|ws://localhost:4000/trace| UV
  UV --> SQ
  UV --> UP
```

No cloud. Docker Comoptional (server only). See DEPLOYMENT_GUIDE.

## 6. Runtime view — tweet pipeline (sequence)

```mermaid
sequenceDiagram
  participant App as Flutter App
  participant API as FastAPI
  participant Q as TQueue jobs
  participant W as Workers
  participant G as Graph
  participant TL as Timeline Queue
  participant TR as Tracer

  App->>API: POST /tweets
  API->>Q: enqueue ingest (O(1))
  API-->>App: 202 Accepted
  Q->>W: dequeue ingest
  W->>W: validate + store tweet
  W->>Q: enqueue fanout
  W->>TR: trace event(s)
  Q->>W: dequeue fanout
  W->>G: neighbors(author) O(deg)
  W->>TL: append to each follower queue O(1)
  W->>Q: enqueue index
  Q->>W: dequeue index
  W->>W: Trie.insert + AVL.upsert
  W->>TR: trace events
```

## 7. Threading & concurrency model

- **Main thread:** uvicorn async event loop (HTTP + WS).
- **Worker threads:** 4 named threads (ingest, fanout, index, trending) each looping `job_queue.dequeue()`.
- **Shared state:** structures guarded by a single coarse `threading.RLock` per structure in v1 (simplicity over fine-grained locks; demo scale). Documented as ADR-010.
- **SQLite:** one connection with `check_same_thread=False` + lock, or write serialized via main-thread executor — decision TASK-005.

## 8. Scalability stance (v1)

| Concern | Stance |
|---------|--------|
| Users | Single process sufficient for seed scale |
| Hot keys (celebrities) | Fan-in read path (FR-024) |
| Timeline size | Hard cap 800 (NFR-004) |
| Trace flood | Batching ≤ 20 FPS client-side |
| Horizontal scale | Explicitly out of scope (ADR-008) |

## 9. Quality attributes

| Attribute | Mechanism |
|-----------|-----------|
| Demo reliability | Offline-first, seed data, localhost |
| Explainability | TraceEmitter on every DSA op |
| Testability | core_dsa pure + pytest; API via httpx |
| Continuity | AGENTS/PROJECT_STATE/NEXT_TASK protocol |

## 10. Architecture constraints (from ADRs)

1. Local hosting only (ADR-001).  
2. Flutter single codebase Android→web (ADR-002).  
3. Self-written DSA, not third-party graph/queue libs (ADR-003).  
4. SQLite (ADR-004).  
5. In-process queues, not Celery/RabbitMQ (ADR-005).  
6. Tkinter for Tracer (ADR-007).  
7. Monolith (ADR-008).
