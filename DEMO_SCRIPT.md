# DEMO_SCRIPT.md — 10-Step Defense Demo (F-24 / TC-E2E)

**Target time:** ≤ 10 minutes  
**Audience:** panel watching phone/emulator + projector Tracer  
**Rule:** every step must show a Tracer highlight (matrix below).  
**Prereqs:** server up + seed loaded + Tracer connected (see README Quick Start).

---

## Setup (before panel arrives)

```powershell
# Terminal 1 — server
cd "E:\College\DSA 2"
.\.venv\Scripts\python.exe scripts/seed.py --reset --users 50 --tweets 200
.\.venv\Scripts\uvicorn.exe src.server.main:app --port 4000

# Terminal 2 — Tracer
.\.venv\Scripts\python.exe src/tracer_gui/console.py
# Connect dialog default: ws://localhost:4000/trace → status dot green

# Terminal 3 — app
cd src/mobile
flutter run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000
# Physical phone: adb reverse tcp:4000 tcp:4000 + BASE_URL=http://localhost:4000
```

**Fallbacks:** Chrome web build (`flutter run -d chrome`), pre-seeded accounts `user00` / `DemoPass123`.

---

## The 10 steps

| # | User action | Where | Expected Tracer highlight | TC |
|---|-------------|-------|---------------------------|----|
| 1 | **Signup** new handle | App S1 Auth | Request frames (Stack) + Graph vertex + timeline Queue init | TC-E2E-01 |
| 2 | **Upload avatar** | Profile → camera | Tree path walk `uploads/aa/bb/…` O(depth) | TC-E2E-02 |
| 3 | **Post tweet** | Compose → Post | Queue pipeline (ingest→fanout→index→trending) → Graph → Trie → AVL | TC-E2E-03 |
| 4 | **Follow** a user | Who-to-follow / Profile | Graph add_edge + Queue backfill ≤50 | TC-E2E-04 |
| 5 | **Open timeline** | Home | Queue peek + celebrity fan-in merge | TC-E2E-05 |
| 6 | **Search `#ai`** | Search tab | Trie path / prefix_search | TC-E2E-06 |
| 7 | **Undo** compose text | Compose → Undo | Client Stack pop (label in UI; server frames also pop) | TC-E2E-07 |
| 8 | **Back** from profile | Android back / web | Navigator Stack pop + request.exit frame | TC-E2E-08 |
| 9 | **Open Trending** | Trending tab | AVL top_k / possible rotation | TC-E2E-09 |
| 10 | **Who to follow** | Drawer → Who to follow | Graph BFS 2-hop | TC-E2E-10 |

---

## Narration cheat-sheet (≤30s each)

1. **Signup** — “Every request opens a Stack frame; signup allocates a Graph vertex and an empty timeline Queue (O(1)).”
2. **Avatar** — “File path is a directory Tree; we walk 3 levels — that’s O(depth).”
3. **Post** — “Accept is O(1) enqueue; workers fan out to follower Queues, index into a Trie, score topics in a self-balancing AVL.”
4. **Follow** — “Edge insert O(1); we backfill up to 50 recent tweets into your timeline Queue.”
5. **Timeline** — “Read is O(1) peek plus merge for celebrities (>1000 followers) who skip push.”
6. **Search** — “Prefix walk O(len), then posting list hydrates tweets.”
7. **Undo** — “Compose keeps a client-side Stack; each keystroke pushes, Undo pops (O(1)).”
8. **Back** — “Navigator is a Stack; server finally-block pops the request frame.”
9. **Trending** — “AVL keeps scores balanced; top-10 is O(log n + k) collect.”
10. **Suggestions** — “Two-hop BFS over the follow Graph ranks friend-of-friends.”

---

## Pass criteria

- [ ] All 10 steps complete without app crash or server 5xx  
- [ ] Tracer shows ≥1 structure highlight per step (colors: Queue purple, Stack orange, Tree green, Graph blue)  
- [ ] Log pane filter by `trace_id` works once  
- [ ] C++ toggle in code pane shows static mapping (optional flourish)

## Emergency (see TROUBLESHOOTING §8)

| Failure | Action |
|---------|--------|
| Phone offline | Switch to Chrome web build |
| Emulator dead | `adb reverse` physical phone |
| Tracer dead | Continue app demo; show screenshots |
| Data weird | `seed.py --reset` + restart server |
