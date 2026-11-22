# DATA_FLOW.md — Data Flow Diagrams

## DFD Level 0

```mermaid
flowchart LR
  U[User - Android/Web] -->|1 signup/login/tweet/follow/read| P[Process - FastAPI + workers]
  P -->|2 JWT/responses| U
  P -->|3 persist| DB[(SQLite)]
  P -->|4 write files| FS[(uploads tree)]
  P -->|5 trace events| T[Tracer GUI]
  T -.read only.-> P
```

## DFD Level 1 — major flows

### Flow A: Tweet creation (write path)

| Step | Data | In → Out | Structure |
|------|------|----------|-----------|
| A1 | `{text, author, jwt}` | Client → API | — |
| A2 | ingest job | API → ingestQueue | **TQueue.enqueue** |
| A3 | tweet row | Worker → SQLite | — |
| A4 | fanout job | ingest → fanoutQueue | **TQueue** |
| A5 | follower id list | Graph → Worker | **Graph.neighbors** |
| A6 | timeline entries | Worker → per-user queues | **TQueue.enqueue + evict** |
| A7 | index job | fanout → indexQueue | **TQueue** |
| A8 | tokens | Worker → Trie | **Trie.insert** |
| A9 | topic scores | Worker → AVL | **AVL.upsert** |
| A10 | trace events | structures → WS → Tracer | TraceEmitter |

### Flow B: Timeline read (read path)

Client `GET /timeline` → TimelineService → **TQueue.peek** (40 ids) → **Graph** scan celebrities → merge by snowflake id → SQLite batch fetch bodies → JSON → client list.

### Flow C: Follow write

Client → SocialGraphService → **Graph.add_edge** ×2 → backfill select tweets → **TQueue.enqueue** ×n → response → trace events.

### Flow D: Search

Client `GET /suggest|search` → SearchService → **Trie.prefix_search / posting scan** → JSON → trace event (read op).

### Flow E: Avatar upload

Client multipart → MediaService → validate → **directory Tree path compute/walk** → filesystem write → DB update → trace event.

### Flow F: Auth

signup/login → AuthService → PBKDF2 → DB → (signup only) **Graph.add_vertex + TQueue init** → JWT → client storage.

### Flow G: Trace (observation plane)

Any `_op()` / request middleware → TraceEvent → ring buffer + WS broadcast → Tracer panes (log/code/canvas/complexity).

## Data stores at rest

| Store | Contents | Rebuildable? |
|-------|----------|--------------|
| SQLite users/tweets/follows/notifications | Source of truth | No (backup = copy file) |
| In-memory timeline queues | Hot path | Yes — rebuild from tweets+follows |
| In-memory Trie/AVL/Graph edges | Hot path | Yes — rebuild by reindex script |
| uploads/ tree | Avatar binaries | No (user re-upload) |
| Tracer ring buffer | Ephemeral | Yes |

## Data retention / caps

| Data | Cap |
|------|-----|
| Timeline queue | 800 |
| Backfill on follow | 50 tweets |
| Autocomplete results | 10 |
| Trending list | 10 |
| Tracer events | 1000 |
| Avatar size | 2 MB |
| Tweet length | 280 chars |

## External integrations

**None.** All offline after install (INTEGRATIONS.md documents the zero-external stance + optional dev tools).
