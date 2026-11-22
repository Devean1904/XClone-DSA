# PRD.md — Product Requirements Document

| Field | Value |
|-------|-------|
| Product | XClone-DSA |
| Version | 0.1.0-planning |
| Status | Draft — approved by project brief |
| Author | Project team (documented via AI bootstrap) |
| Date | 2026-11-20 |

## 1. Purpose

Build a working clone of X (Twitter's) core user experiences whose backend is explicitly architected on four data-structure families (Queue, Stack, Tree, Graph), plus a desktop Tracer program that visualizes those structures live. Primary consumers: the project team (build), classmates/panel (demo/defense), and any AI agent (continuation).

## 2. Problem statement

DSA concepts are taught abstractly. Students need a concrete, runnable system where each interaction maps to a specific structure with measurable complexity — and where a second program proves, at runtime, which code path and which structure executed.

## 3. Target users

| Persona | Need |
|---------|------|
| End user (demo account) | Normal Twitter-like flows: post, follow, feed, search, trending |
| Defense panel | Clear, visual explanations of DSA usage per interaction |
| Developer / AI agent | Architecture docs + state files to build/continue without context loss |
| Course examiner (C++ viva) | Ability to explain the same structures in C++ (`cpp_reference/`) |

## 4. Product vision

> A demo-grade X clone where **every tap on the phone lights up a Queue, Stack, Tree, or Graph on the projector**, with complexity labels — built Android-first, ported to web, hosted entirely on localhost.

## 5. Goals (measurable)

| ID | Goal | Metric |
|----|------|--------|
| G-1 | Complete 10-step defense demo without errors | 10/10 steps pass on emulator + PC browser |
| G-2 | Every core feature mapped to a DSA family | 100% of F-01…F-12 rows in FEATURE_MATRIX |
| G-3 | Live trace of DSA ops | ≤ 200 ms from server op to Tracer redraw (batched ≤ 20 FPS) |
| G-4 | Android first, then web | Phase 6 acceptance before Phase 9 starts |
| G-5 | Offline demo | Works with internet disabled after installs |
| G-6 | Explainable in C++ | `cpp_reference/` compiles with `g++ -std=c++17` |

## 6. Non-goals (v1)

- Production scalability (millions of users), CDN, microservices
- iOS build, push notifications, DMs UI (stretch only), ads, video
- Real OAuth providers; strong anti-abuse beyond basic throttling
- Exact visual parity with X (Material approximation is enough)

## 7. Features (summary)

See `FEATURE_MATRIX.md` for the authoritative list (F-01…F-27). Core: auth, avatar (tree paths), tweet pipeline (queue→graph→trie→avl), follow graph, home timeline (queue cap 800), search autocomplete (trie), trending (AVL), who-to-follow (BFS), compose undo (stack), back nav (stack), Tracer 4-pane GUI, Android APK, web port.

## 8. Success criteria for release (demo-ready)

1. Cold start: three commands → server, Tracer, Android emulator ready.
2. Full `DEMO_SCRIPT` (10 interactions) run in ≤ 10 minutes.
3. Tracer shows correct structure + complexity for every step.
4. Same demo passes in Chrome (web port) after Phase 9.

## 9. Assumptions

- Single-machine local hosting (localhost/LAN) is acceptable for the defense.
- Seed scale (≤ 50 users, ≤ 200 tweets) is sufficient to demonstrate complexity classes.
- Flutter is acceptable as the mobile framework for the course context.

## 10. Open questions / pending decisions

| ID | Question | Impact | Status |
|----|----------|--------|--------|
| Q-1 | Exact celebrity threshold default (doc says >1000) | Fan-out vs fan-in split | PENDING — tunable constant, default 1000 |
| Q-2 | Notifications in demo or cut | Phase scope | PENDING — default: stretch, cut first |
| Q-3 | JWT secret storage on demo machine | Security doc | PENDING — `.env` gitignored |

## 11. Related documents

- `docs/01_PRODUCT/SRS.md` (testable requirements FR/NFR)
- `docs/01_PRODUCT/BRD.md` (business/academic context)
- `IMPLEMENTATION_PLAN.md` (phases)
