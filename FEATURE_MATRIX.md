# FEATURE_MATRIX.md — Complete Feature Inventory

Status values: `PLANNED` · `IN_PROGRESS` · `DONE` · `VERIFIED` · `CUT`  
All features are **PLANNED** at version 0.1.0-planning.  
DSA family legend: **Q**=Queue, **S**=Stack, **T**=Tree, **G**=Graph.

## Core features

| ID | Feature | FR | Client | Server / DSA | Family | Phase | Status |
|----|---------|----|--------|--------------|--------|-------|--------|
| F-01 | Sign up / login (JWT) | FR-001 | Android + Web | AuthService, request-frame middleware | S (frames) | 2 | PLANNED |
| F-02 | Profile picture upload | FR-002 | Android + Web | MediaService, directory sharding | T | 5 | PLANNED |
| F-03 | Post tweet (async pipeline) | FR-003 | Android + Web | Ingest/Fanout/Index workers | Q→G→T→T | 3 | PLANNED |
| F-04 | Follow / unfollow | FR-004 | Android + Web | SocialGraphService adjacency lists | G | 3 | PLANNED |
| F-05 | Home timeline (cap 800) | FR-005 | Android + Web | TimelineService, per-user queue + celebrity merge | Q + G | 3 | PLANNED |
| F-06 | Search results | FR-006 | Android + Web | Trie + posting lists | T | 4 | PLANNED |
| F-07 | Autocomplete suggestions | FR-007 | Android + Web | Trie prefix walk | T | 4 | PLANNED |
| F-08 | Trending topics (top 10) | FR-008 | Android + Web | AVL upsert + rightmost top-k | T | 4 | PLANNED |
| F-09 | Who to follow | FR-009 | Android + Web | 2-hop BFS + common neighbors | G | 3 (server), 6 (UI) | PLANNED |
| F-10 | Profile view + counts | FR-010 | Android + Web | degrees from adjacency lists | G | 3 | PLANNED |
| F-11 | Compose undo | FR-011 | Android + Web | Client-side edit stack | S | 6 | PLANNED |
| F-12 | Back navigation | FR-012 | Android + Web | Flutter Navigator (stack) | S | 6 | PLANNED |

## Tracer (Program 2)

| ID | Feature | FR | Phase | Status |
|----|---------|----|-------|--------|
| F-13 | WebSocket `/trace` event stream | FR-020 | 2 | PLANNED |
| F-14 | Interaction log pane | FR-021 | 7 | PLANNED |
| F-15 | Code block highlight + Python/C++ toggle | FR-022 | 7 | PLANNED |
| F-16 | Structure canvas (5 drawings) | FR-023 | 7 | PLANNED |
| F-17 | Complexity / why pane | FR-024 | 7 | PLANNED |
| F-18 | Request frame stack view | FR-025 | 2/7 | PLANNED |

## Platform deliverables

| ID | Feature | FR | Phase | Status |
|----|---------|----|-------|--------|
| F-19 | Android APK (Flutter) | FR-030 | 6 | PLANNED |
| F-20 | Web build (same code) | FR-031 | 9 | PLANNED |
| F-21 | Local hosting + device networking | FR-032 | 0/8 | PLANNED |
| F-22 | Seed dataset (50 users, 200 tweets) | FR-033 | 8 | PLANNED |
| F-23 | cpp_reference (C++17 mirrors) | FR-034 | 10 | PLANNED |
| F-24 | Defense demo script (10 steps) | FR-035 | 10 | PLANNED |

## Stretch (cut-first order if behind)

| ID | Feature | FR | Family | Cut priority |
|----|---------|----|--------|--------------|
| F-25 | Notifications UI | FR-040 | Q | 1st cut |
| F-26 | DMs (per-conversation storage queue + SQLite) | FR-081 | Q | now VERIFIED |
| F-27 | DM API routes (inbox/thread/send/search) | FR-082 | Q | now VERIFIED |
| F-28 | Messages UI (inbox + thread) | FR-083 | Q | now VERIFIED |
| F-29 | Degree-of-separation screen | FR-042 | G | 3rd cut |

Never cut: F-01…F-12, F-13…F-18, F-19, F-20, F-24 (the 10-step demo contract).

## Requirement ↔ feature ↔ test traceability

| Feature | FR | Task | Test IDs |
|---------|----|------|----------|
| F-01 | FR-001 | TASK-005 | TC-AUTH-001… |
| F-02 | FR-002 | TASK-009 | TC-MEDIA-001… |
| F-03 | FR-003 | TASK-007 | TC-TWEET-001… |
| F-04 | FR-004 | TASK-007 | TC-GRAPH-001… |
| F-05 | FR-005 | TASK-007 | TC-TL-001… |
| F-06/F-07 | FR-006/007 | TASK-008 | TC-TRIE-001… |
| F-08 | FR-008 | TASK-008 | TC-AVL-001… |
| F-13…F-18 | FR-020…025 | TASK-002/011 | TC-TRACE-001… |
| F-19 | FR-030 | TASK-010 | TC-AND-001… (flutter test) |
| F-20 | FR-031 | TASK-013 | TC-WEB-001… |
| F-26–F-28 | FR-081…083 | TASK-015 | TC-CHAT-001… (9 tests) + E2E smoke |
