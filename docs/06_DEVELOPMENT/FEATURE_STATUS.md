# FEATURE_STATUS.md — Live Feature Status Board

> Sync with `FEATURE_MATRIX.md`. Status values: PLANNED · IN_PROGRESS · DONE · VERIFIED · CUT.  
> **VERIFIED = AC passed with evidence.** Last updated: 2026-11-22 (Phases 1–10 + DMs F-26…F-28 code complete).

| ID | Feature | Phase | Status | Evidence / AC ref | Updated |
|----|---------|-------|--------|-------------------|---------|
| F-01 | Auth | 2 | VERIFIED | pytest test_auth green | 2026-11-22 |
| F-02 | Avatar tree upload | 5 | VERIFIED | pytest test_media green; path_walk traces | 2026-11-22 |
| F-03 | Tweet pipeline | 3 | VERIFIED | pytest test_tweets green; workers + drain_sync | 2026-11-22 |
| F-04 | Follow graph | 3 | VERIFIED | pytest test_graph_api green | 2026-11-22 |
| F-05 | Home timeline | 3 | VERIFIED | pytest test_timeline green (cap 800 + celebrity) | 2026-11-22 |
| F-06 | Search | 4 | VERIFIED | pytest test_search green | 2026-11-22 |
| F-07 | Autocomplete | 4 | VERIFIED | GET /suggest tests | 2026-11-22 |
| F-08 | Trending AVL | 4 | VERIFIED | GET /trending tests | 2026-11-22 |
| F-09 | Who to follow | 3/6 | VERIFIED | /suggestions API + Flutter screen | 2026-11-22 |
| F-10 | Profile degrees | 3 | VERIFIED | profile followers/following counts | 2026-11-22 |
| F-11 | Compose undo | 6 | VERIFIED | undo_stack_test LIFO | 2026-11-22 |
| F-12 | Back nav stack | 6 | VERIFIED | Flutter Navigator + request.exit frames | 2026-11-22 |
| F-13 | WS /trace | 2 | VERIFIED | TC-TRACE-001…004 | 2026-11-22 |
| F-14 | Tracer log pane | 7 | DONE (code) | LogPane + filter; live soak = demo | 2026-11-22 |
| F-15 | Code pane toggle | 7 | DONE (code) | Python/C++ static map + tests import | 2026-11-22 |
| F-16 | Structure canvas | 7 | VERIFIED | draw unit tests (queue/stack/trie/avl/graph) | 2026-11-22 |
| F-17 | Complexity pane | 7 | DONE (code) | ComplexityPane.show(dsa) | 2026-11-22 |
| F-18 | Frame stack view | 2/7 | VERIFIED | Frame enter/exit events + stack drawer | 2026-11-22 |
| F-19 | Android APK | 6 | DONE (code) | analyze/test clean; `flutter build apk` available; device E2E = demo | 2026-11-22 |
| F-20 | Web build | 9 | VERIFIED | `flutter build web` → build/web; 3 CORS tests | 2026-11-22 |
| F-21 | Local hosting/network | 0/8 | DONE | seed+docs; physical phone live pass = demo day | 2026-11-22 |
| F-22 | Seed data | 8 | VERIFIED | seed.py → 50 users / 200 tweets / 300 follows; AC-F22-1 tests | 2026-11-22 |
| F-23 | cpp_reference | 10 | VERIFIED | g++ compile exit 0; demo.exe runs 5 sections (AC-F23-1) | 2026-11-22 |
| F-24 | Demo script | 10 | DONE (script) | DEMO_SCRIPT.md 10-step matrix; live 10/10 = rehearsal | 2026-11-22 |
| F-25 | Notifications UI | stretch | PLANNED (cut 1st) | — | 2026-11-20 |
| F-26 | DMs (storage: per-conversation FIFO + SQLite) | stretch | VERIFIED | TQueue + DB migration 002, 9 TC-CHAT-*, E2E smoke | 2026-11-22 |
| F-27 | DM API + SRS FR-081/082 | stretch | VERIFIED | GET /messages, GET /messages/{id}, POST /messages/{id}, GET /search/users | 2026-11-22 |
| F-28 | Messages UI (inbox + thread) | stretch | VERIFIED | MessagesScreen + ChatThreadScreen; flutter analyze/test green | 2026-11-22 |
| F-29 | Degree of separation | stretch | PLANNED (cut 3rd) | — | 2026-11-20 |

## Rollup

| Status | Count |
|--------|-------|
| VERIFIED | 21 |
| DONE (unverified / partial live) | 6 |
| IN_PROGRESS | 0 |
| PLANNED | 3 (stretch cuts) |
| CUT | 0 |
