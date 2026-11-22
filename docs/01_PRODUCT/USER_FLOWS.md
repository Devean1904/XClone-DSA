# USER_FLOWS.md — User Journeys and Workflows

Conventions: `→` user action; boxes are steps; DSA tags show what the Tracer will highlight.

## Flow 1 — New user onboarding (FR-001, FR-004)

```mermaid
flowchart TD
  A[Open app] --> B{Have account?}
  B -->|No| C[Enter handle name password]
  C --> D[POST /auth/signup]
  D --> E[Server: hash password insert user]
  E --> F[Create Graph vertex + empty Queues]
  F --> G[Return JWT]
  G --> H[Home feed empty state]
  B -->|Yes| I[POST /auth/login]
  I --> G
```

Tracer: Stack frames push/pop; Graph vertex creation; Queue init.

## Flow 2 — Post a tweet (FR-020…FR-026) — the flagship flow

```mermaid
flowchart TD
  A[Tap Compose] --> B[Type text / undo edits Stack]
  B --> C[Send POST /tweets]
  C --> D[202 Accepted instantly]
  D --> E[ingestQueue enqueue Q]
  E --> F[IngestWorker dequeue Q]
  F --> G[Validate + store tweet + snowflake id]
  G --> H[fanoutQueue enqueue Q]
  H --> I[FanoutWorker: Graph.neighbors G]
  I --> J{followers > 1000?}
  J -->|No| K[Append to each timeline Queue cap 800 Q]
  J -->|Yes| L[Skip push - fan-in at read]
  K --> M[indexQueue enqueue Q]
  M --> N[IndexWorker: Trie.insert T]
  N --> O[AVL.upsert topic T]
  O --> P[Notification enqueue Q - stretch]
  P --> Q[Feed refresh: Queue peek + merge]
```

## Flow 3 — Follow (FR-030…FR-032)

Open profile → Tap Follow → `POST /users/{id}/follow` → Graph addEdge both directions O(1) → backfill ≤ 50 tweets into my timeline Queue → feed shows recent posts → Tracer highlights edges + queue appends.

## Flow 4 — Home timeline read (FR-040)

Pull-to-refresh → `GET /timeline` → peek head of timeline Queue O(1) → scan follow list for celebrities (Graph) → merge pushed + pulled by ID order → hydrate bodies → render list.

## Flow 5 — Search (FR-041, FR-042)

Focus search box → type prefix → debounced `GET /suggest?q=` → Trie prefix walk O(len) → dropdown → select → `GET /search?q=` → posting list scan O(len+k) → results list.

## Flow 6 — Trending (FR-043)

Open Trending tab → `GET /trending` → AVL rightmost top-10 → list with scores → (background: trending worker updates AVL continuously; Tracer may show rotation).

## Flow 7 — Who to follow (FR-033)

Open suggestions → server 2-hop BFS + common neighbors → cards with "N mutual" → tap Follow → Flow 3.

## Flow 8 — Avatar upload (FR-011, FR-012)

Profile → Edit avatar → image picker → `POST /users/me/avatar` → validate mime/size → Tree path `uploads/ab/cd/…` walk → save → update row → avatar reloads → Tracer animates path walk.

## Flow 9 — Compose undo & back (FR-051, FR-052)

Compose: each edit pushes undo Stack; Undo pops → text restored O(1).  
Anywhere: Back pops Navigator Stack (client demo) while server request frames also pop in Tracer.

## Flow 10 — Defense demo journey (F-24)

Panel watches phone + projector Tracer: signup → avatar → post → follow → timeline → search → undo → back → trending → who-to-follow (exactly the 10 rows in `DEMO` section of IMPLEMENTATION_PLAN / TEST_PLAN).

## Error paths (common)

| Step | Failure | User sees | System behavior |
|------|---------|-----------|-----------------|
| Signup | Handle taken | Inline error | 409; no partial graph vertex |
| Upload | >2 MB or wrong mime | Toast error | 400; no file written |
| Tweet | Empty/too long text | Validation error | 400 before enqueue |
| Timeline | Cache miss (dormant user) | Feed rebuild | Rebuild from DB + graph on read |
| Tracer WS | Server restart | Log pane message | Auto-reconnect with backoff |
