# SRS.md — Software Requirements Specification

| Field | Value |
|-------|-------|
| Project | XClone-DSA v0.1.0-planning |
| Status | Draft — requirements baselined for Phase 0–10 |
| Convention | FR-xxx functional, NFR-xxx non-functional; each maps to features/tasks/tests |

**Priority:** M = must (demo contract), S = should (stretch), C = cut-first.

## 1. Functional requirements

### 1.1 Authentication & accounts

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-001 | The system shall allow a user to sign up with unique handle, name, password and receive a JWT on success. | M | F-01 | TASK-004 | TC-AUTH-001…003 |
| FR-002 | The system shall allow login with handle+password returning JWT (≤ 500 ms local). | M | F-01 | TASK-004 | TC-AUTH-004 |
| FR-003 | The system shall hash passwords with PBKDF2-HMAC-SHA256 (≥ 100k iterations) and never store plaintext. | M | F-01 | TASK-004 | TC-AUTH-005 |
| FR-004 | On signup the system shall create: user row, empty Graph vertex (following/followers), empty timeline Queue (cap 800), empty notification Queue. | M | F-01 | TASK-004 | TC-AUTH-006 |

### 1.2 Profiles & media

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-010 | The system shall return a user profile with follower/following counts derived from Graph degrees. | M | F-10 | TASK-006 | TC-GRAPH-005 |
| FR-011 | The system shall accept avatar upload (JPEG/PNG ≤ 2 MB) and store it under a sharded directory path derived from user id (e.g. `uploads/ab/cd/ab…cd.jpg`). | M | F-02 | TASK-008 | TC-MEDIA-001…003 |
| FR-012 | The system shall resolve an existing avatar path by walking directory levels (Tree traversal, O(depth)). | M | F-02 | TASK-008 | TC-MEDIA-004 |

### 1.3 Tweets & pipeline

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-020 | The system shall accept POST /tweets and respond 202 with a job accepted (async processing). | M | F-03 | TASK-005 | TC-TWEET-001 |
| FR-021 | The system shall process tweets through a FIFO pipeline: ingest → store → fan-out → index → trending, using TQueue jobs. | M | F-03 | TASK-005 | TC-TWEET-002 |
| FR-022 | The system shall generate time-sortable unique tweet IDs (snowflake-style layout documented in ADR-006). | M | F-03 | TASK-005 | TC-TWEET-003 |
| FR-023 | The system shall append the tweet ID to each follower's timeline Queue (author with followers ≤ 1000) and evict oldest when size > 800. | M | F-05 | TASK-006 | TC-TL-001…002 |
| FR-024 | The system shall NOT push fan-out for authors with followers > 1000 (celebrity); readers merge celebrity tweets at read time (fan-in). | M | F-05 | TASK-006 | TC-TL-003 |
| FR-025 | The system shall insert tweet tokens and hashtags into a Trie with tweet-ID posting lists. | M | F-06 | TASK-007 | TC-TRIE-001 |
| FR-026 | The system shall update topic scores in an AVL tree (insert or update with rebalance). | M | F-08 | TASK-007 | TC-AVL-001…002 |

### 1.4 Social graph

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-030 | Follow shall add directed edges both directions in adjacency lists in O(1). | M | F-04 | TASK-006 | TC-GRAPH-001 |
| FR-031 | Unfollow shall remove both directed edges in O(1). | M | F-04 | TASK-006 | TC-GRAPH-002 |
| FR-032 | Follow shall backfill up to 50 recent tweets of the followee into the follower's timeline Queue. | M | F-04 | TASK-006 | TC-GRAPH-003 |
| FR-033 | Who-to-follow shall return candidates via 2-hop BFS ranked by common-neighbor count. | M | F-09 | TASK-006 | TC-GRAPH-006…007 |

### 1.5 Timeline, search, trending

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-040 | GET /timeline shall return newest-first tweets from the user's timeline Queue plus merged celebrity fan-in, ordered by tweet ID. | M | F-05 | TASK-006 | TC-TL-004 |
| FR-041 | GET /search?q= shall return tweets whose Trie posting list matches the prefix/token. | M | F-06 | TASK-007 | TC-TRIE-003 |
| FR-042 | GET /suggest?q= shall return autocomplete suggestions in O(len(q)). | M | F-07 | TASK-007 | TC-TRIE-004 |
| FR-043 | GET /trending shall return top 10 topics by score via AVL rightmost traversal in O(log n + k). | M | F-08 | TASK-007 | TC-AVL-003 |

### 1.6 Client (Android / Web)

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-050 | The Android app shall provide screens: Auth, Home, Compose, Profile, Search, Trending, Who-to-follow, (Notifications stretch), Avatar upload. | M | F-19 | TASK-009 | TC-AND-001… |
| FR-051 | Compose shall maintain a local undo Stack; Undo restores previous text in O(1). | M | F-11 | TASK-009 | TC-AND-010 |
| FR-052 | Navigation back shall pop the Flutter Navigator stack (client Stack demo). | M | F-12 | TASK-009 | TC-AND-011 |
| FR-053 | The app shall target base URL switchable among `localhost:4000`, `10.0.2.2:4000`, LAN IP, via a config value. | M | F-19/F-21 | TASK-009/012 | TC-AND-012 |
| FR-054 | After Phase 9, the same Flutter code shall build and run as web in Chrome with identical API contract. | M | F-20 | TASK-013 | TC-WEB-001… |

### 1.7 Tracer (Program 2)

| ID | Requirement | Priority | Feature | Task | Tests |
|----|-------------|----------|---------|------|-------|
| FR-060 | The server shall emit a JSON trace event for every instrumented DSA operation and request frame via WebSocket `/trace`. | M | F-13 | TASK-002/004 | TC-TRACE-001 |
| FR-061 | The Tracer shall display an interaction log filterable by traceId. | M | F-14 | TASK-011 | TC-TRACE-002 |
| FR-062 | The Tracer shall show the active code snippet with highlighted line and Python/C++ toggle. | M | F-15 | TASK-011 | TC-TRACE-003 |
| FR-063 | The Tracer shall draw live states: queue boxes, stack plates, trie nodes, AVL with rotations, graph subgraph (≤ 30 nodes). | M | F-16 | TASK-011 | TC-TRACE-004…008 |
| FR-064 | The Tracer shall display best/avg/worst complexity and a one-line why for the active operation. | M | F-17 | TASK-011 | TC-TRACE-009 |
| FR-065 | The Tracer shall batch/redraw at ≤ 20 FPS and retain ≤ 1000 events (ring buffer). | M | — | TASK-011 | TC-TRACE-010 |

### 1.8 Platform / stretch

| ID | Requirement | Priority | Feature |
|----|-------------|----------|---------|
| FR-070 | System shall run fully on localhost with optional LAN device access (10.0.2.2 / LAN IP / adb reverse). | M | F-21 |
| FR-071 | Seed script shall create 50 users and 200 tweets with follow edges. | M | F-22 |
| FR-072 | `cpp_reference/` shall contain compiling mirrors of the five structures + main demo. | M | F-23 |
| FR-080 | Notifications: enqueue per-user events and expose GET /notifications. | S | F-25 |
| FR-081 | DMs: per-conversation FIFO queues (SQLite `messages` table, `state.chat_queues`). | S | F-26 |
| FR-082 | DM API: `GET /messages` (inbox), `GET /messages/{user_id}` (thread), `POST /messages/{user_id}` (send), `GET /search/users?q=`. | S | F-27 |
| FR-083 | Messages UI: inbox + full-thread screen with send form (Flutter). | S | F-28 |
| FR-084 | Degree-of-separation screen via BFS. | S | F-29 |

## 2. Non-functional requirements

| ID | Category | Requirement | Target |
|----|----------|-------------|--------|
| NFR-001 | Performance | Home timeline API p95 latency (local, seed data) | ≤ 200 ms |
| NFR-002 | Performance | Autocomplete p95 | ≤ 50 ms |
| NFR-003 | Performance | DSA op emit → Tracer visual update | ≤ 200 ms (post-batching) |
| NFR-004 | Capacity | Timeline queue hard cap | 800 entries |
| NFR-005 | Capacity | Seed scale | 50 users, 200 tweets |
| NFR-006 | Availability | Demo path availability offline | 100% after install |
| NFR-007 | Security | Passwords hashed (FR-003); JWT required on write routes; no secrets in git | Pass audit |
| NFR-008 | Security | Upload validation: mime + size limit | 2 MB |
| NFR-009 | Usability | Demo script completable by a second person using only README | ≤ 10 min |
| NFR-010 | Maintainability | Continuity files updated per session; docs audit passes | `DOCUMENTATION_AUDIT.md` |
| NFR-011 | Portability | Server runs on Windows (primary) with POSIX-compatible paths | Pass |
| NFR-012 | Compatibility | Web port: Chrome latest; Android: API 24+ (Flutter default min) | Pass |
| NFR-013 | Observability | Server logs each request with traceId; Tracer shows errors in log pane | Pass |
| NFR-014 | Testability | core_dsa ≥ 90% line coverage by unit tests | pytest-cov optional; all ops tested |

## 3. Traceability rules

- Every M-priority FR appears in `FEATURE_MATRIX.md` and `TASK_TRACKER.md`.
- Every FR with test IDs appears in `docs/07_TESTING/TEST_CASES.md`.
- ADRs record decisions that constrain FRs (e.g., ADR-001 local hosting → FR-070).

## 4. Out-of-scope requirements

See PRD §6. No SLA beyond NFR-001/002; no horizontal scaling requirements in v1 (ADR-008).
