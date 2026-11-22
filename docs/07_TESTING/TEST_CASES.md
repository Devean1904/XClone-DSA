# TEST_CASES.md — Test Case Catalog

Status: Planned (no code yet). IDs link from SRS/FEATURE_MATRIX/ACCEPTANCE.

---

## Health / bootstrap

| ID | Title | Steps | Expected | Maps |
|----|-------|-------|----------|------|
| TC-HEALTH-001 | GET /health | GET /health | 200, status=ok | TASK-001 |

## core_dsa — Queue (TC-DSA-Q)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-DSA-Q-001 | enqueue/dequeue FIFO order | [1,2,3] out in order | FR-021 |
| TC-DSA-Q-002 | peek does not remove | len unchanged | FR-040 |
| TC-DSA-Q-003 | dequeue empty raises | EmptyQueue | — |
| TC-DSA-Q-004 | evict_if_full keeps cap | len==800, oldest gone | FR-023 |
| TC-DSA-Q-005 | _op emits event | emitter received enqueue O(1) | FR-060 |

## Stack (TC-DSA-S)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-DSA-S-001 | LIFO order | last pushed popped first | FR-051 |
| TC-DSA-S-002 | peek stable | top not removed | — |
| TC-DSA-S-003 | pop empty raises | EmptyStack | — |
| TC-DSA-S-004 | frame push/pop pair | depth 0 after exit | FR-060 |

## Trie (TC-DSA-T)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-DSA-T-001 | insert+search hit | True | FR-025 |
| TC-DSA-T-002 | search miss | False | FR-041 |
| TC-DSA-T-003 | prefix_search shares path | returns completions | FR-042 |
| TC-DSA-T-004 | prefix empty root | all words ≤ limit | FR-042 |
| TC-DSA-T-005 | case-fold | "AI"=="ai" | — |
| TC-DSA-T-006 | posting list accumulates | ids for same word | FR-041 |
| TC-DSA-T-007 | posting cap trim | ≤ cap, FIFO drop | NFR |
| TC-DSA-T-008 | snapshot depth cap | JSON safe size | FR-063 |

## AVL (TC-DSA-A)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-DSA-A-001 | upsert new key | get returns score | FR-026 |
| TC-DSA-A-002 | upsert existing | score updated, no dup | FR-026 |
| TC-DSA-A-003 | sequential insert keeps balanced | height ≤ 1.44 log2(n+2) | FR-026 |
| TC-DSA-A-004 | forced LL rotation | left-left case rebalances | FR-026 |
| TC-DSA-A-005 | forced RR rotation | … | FR-026 |
| TC-DSA-A-006 | forced LR rotation | … | FR-026 |
| TC-DSA-A-007 | forced RL rotation | … | FR-026 |
| TC-DSA-A-008 | top_k sorted desc | scores descending | FR-043 |
| TC-DSA-A-009 | top_k k>n | returns n items | FR-043 |
| TC-DSA-A-010 | rotation emits trace | dsa.type=AVL op=rotate | FR-060 |

## Graph (TC-DSA-G)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-DSA-G-001 | add_edge both directions | neighbors both ways | FR-030 |
| TC-DSA-G-002 | remove_edge | gone both ways | FR-031 |
| TC-DSA-G-003 | add_edge idempotent | no dup entries | — |
| TC-DSA-G-004 | degree counts | matches set sizes | FR-010 |
| TC-DSA-G-005 | neighbors empty vertex | [] or auto-vertex policy documented | — |
| TC-DSA-G-006 | bfs_depth 2 | only ≤2 hops | FR-033 |
| TC-DSA-G-007 | common_neighbors | correct intersection size | FR-033 |
| TC-DSA-G-008 | self-loop rejected | Validation error | — |
| TC-DSA-G-009 | snapshot subgraph cap | ≤30 nodes in state | FR-063 |
| TC-DSA-G-010 | trace on add_edge | Graph op O(1) event | FR-060 |

## Auth API (TC-AUTH)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-AUTH-001 | signup success | 201 + token + user | FR-001 |
| TC-AUTH-002 | duplicate handle | 409, no 2nd row | FR-001 |
| TC-AUTH-003 | weak password | 400 | FR-001 |
| TC-AUTH-004 | login ok/bad | 200 / 401 | FR-002 |
| TC-AUTH-005 | hash format | pbkdf2_…$; plaintext absent | FR-003 |
| TC-AUTH-006 | signup initializes graph+queues | vertex exists; queue len 0 | FR-004 |
| TC-AUTH-007 | protected route no JWT | 401 | SECURITY |

## Tweet API (TC-TWEET)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-TWEET-001 | POST returns 202 fast | status 202 + trace_id | FR-020 |
| TC-TWEET-002 | pipeline completes | row exists after workers drain (join/poll) | FR-021 |
| TC-TWEET-003 | id monotonic-ish | larger id ≥ created later (unit clock) | FR-022 |
| TC-TWEET-004 | empty text | 400 | — |

## Timeline (TC-TL)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-TL-001 | fan-out to followers | each queue contains id | FR-023 |
| TC-TL-002 | cap 800 eviction | len 800; oldest removed | FR-023 |
| TC-TL-003 | celebrity no push | follower queues unchanged; still visible via merge | FR-024 |
| TC-TL-004 | GET order | newest first by id | FR-040 |
| TC-TL-005 | merge celebrity+pushed | no dups; order correct | FR-040 |

## Graph API (TC-GRAPH)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-GRAPH-001 | follow creates edges | both directions in DB/memory | FR-030 |
| TC-GRAPH-002 | unfollow removes | both gone | FR-031 |
| TC-GRAPH-003 | backfill ≤50 | queue gains min(50, n) in order | FR-032 |
| TC-GRAPH-004 | profile counts | followers/following match | FR-010 |
| TC-GRAPH-005 | suggestions mutuals | mutual>0 users only | FR-033 |
| TC-GRAPH-006 | no self-follow | 400 | — |
| TC-GRAPH-007 | follow twice idempotent | 200 second time | — |

## Search / Trending (TC-TRIE, TC-AVL)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-TRIE-001 | indexed tweet searchable | appears in results | FR-041 |
| TC-TRIE-002 | suggest prefix | ≤10 strings | FR-042 |
| TC-TRIE-003 | no match | empty list 200 | FR-041 |
| TC-TRIE-004 | suggest timing sanity | well under 50ms local (log) | NFR-002 |
| TC-AVL-001 | trending endpoint top10 | sorted desc ≤10 | FR-043 |
| TC-AVL-002 | score updates move rank | order changes | FR-026 |

## Media (TC-MEDIA)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-MEDIA-001 | valid jpg | path aa/bb; 200 url | FR-011 |
| TC-MEDIA-002 | oversize/wrong mime | 400; no file | NFR-008 |
| TC-MEDIA-003 | path walk state | path_walk array in response/trace | FR-012 |
| TC-MEDIA-004 | GET /uploads | serves bytes | FR-011 |

## Trace (TC-TRACE)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-TRACE-001 | event schema | all required fields present | FR-060 |
| TC-TRACE-002 | ring buffer cap | len ≤1000 | FR-065 |
| TC-TRACE-003 | correlation | same trace_id across request ops | FR-060 |
| TC-TRACE-004 | worker thread emit | events arrive on WS (integration) | FR-060 |
| TC-TRACE-005 | throttle math | scheduler ≤20 FPS (unit) | FR-065 |

## Flutter (TC-AND, TC-WEB)

| ID | Title | Expected | Maps |
|----|-------|----------|------|
| TC-AND-001 | widget tweet card renders | text visible | F-19 |
| TC-AND-010 | undo stack widget | undo restores | FR-051 |
| TC-AND-011 | navigator back | pops to home | FR-052 |
| TC-AND-012 | base_url dart-define | client hits configured URL | FR-053 |
| TC-WEB-001 | web build runs | chrome loads login | FR-054 |
| TC-WEB-002 | demo on web | checklist pass | FR-054 |

## E2E demo (TC-E2E) — manual checklist mirrors DEMO_SCRIPT

| ID | Step | Expected Tracer highlight |
|----|------|---------------------------|
| TC-E2E-01 | Signup | Stack frames + Graph vertex + Queue init |
| TC-E2E-02 | Avatar | Tree path walk |
| TC-E2E-03 | Post tweet | Q pipeline → G → T → T |
| TC-E2E-04 | Follow | Graph edges + Queue backfill |
| TC-E2E-05 | Timeline | Queue peek + merge |
| TC-E2E-06 | Search #ai | Trie path |
| TC-E2E-07 | Undo | Stack pop (client) |
| TC-E2E-08 | Back | Navigator pop |
| TC-E2E-09 | Trending | AVL top-k / rotation |
| TC-E2E-10 | Who to follow | 2-hop BFS |

## DB (TC-DB)

| ID | Title | Expected |
|----|-------|----------|
| TC-DB-001 | migrations apply | schema_version=1; FK check clean |
| TC-DB-002 | seed counts | 50 users, ≥200 tweets |
| TC-DB-003 | seed idempotent | second run without --reset fails safely or no dup |
