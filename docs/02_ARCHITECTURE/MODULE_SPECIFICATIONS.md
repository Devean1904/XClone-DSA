# MODULE_SPECIFICATIONS.md — Module Contracts

Each module: purpose, public API, dependencies, invariants, tests. Requirement IDs in brackets.

## 1. `core_dsa.emitter.TraceEmitter` [FR-060]

| | |
|--|--|
| Purpose | Single funnel for all trace events |
| API | `emit(event: TraceEvent) -> None`; `set_websocket_sender(fn)`; `ring() -> list[TraceEvent]` |
| Deps | stdlib only |
| Invariants | Never raises to caller (errors logged); ring ≤ 1000 |
| Tests | TC-TRACE-001 |

## 2. `core_dsa.queue.TQueue` [FR-021]

| | |
|--|--|
| Purpose | FIFO jobs and timeline storage |
| API | `enqueue(item, *, evict_if_full=None)`, `dequeue()`, `peek()`, `__len__` |
| Deps | emitter (via base) |
| Invariants | dequeue on empty raises `EmptyQueue`; `evict_if_full` removes oldest when exceeded |
| Tests | TC-DSA-Q-001…005 |

## 3. `core_dsa.stack.TStack` [FR-051 server frames]

| | |
|--|--|
| Purpose | LIFO history / request frames |
| API | `push`, `pop`, `peek`, `__len__` |
| Invariants | pop on empty raises `EmptyStack` |
| Tests | TC-DSA-S-001…004 |

## 4. `core_dsa.trie.Trie` [FR-025, FR-041, FR-042]

| | |
|--|--|
| Purpose | Prefix index for search/suggest |
| API | `insert(word, payload_id)`, `search(word) -> bool`, `prefix_search(prefix, limit=10) -> list[str]`, `postings(prefix) -> list[int]` |
| Invariants | Case-folded ASCII+unicode keys; postings deduped, bounded (cap 1000 ids/node, FIFO trim) |
| Tests | TC-DSA-T-001…008 |

## 5. `core_dsa.avl.AVLTree` [FR-026, FR-043]

| | |
|--|--|
| Purpose | Scored topics with O(log n) updates |
| API | `upsert(key, score)`, `top_k(k) -> list[(key,score)]`, `get(key)`, `height()` |
| Invariants | AVL balance always true after every public op; scores comparable numbers |
| Tests | TC-DSA-A-001…010 (include forced LL/RR/LR/RL) |

## 6. `core_dsa.graph.Graph` [FR-030…033, FR-010]

| | |
|--|--|
| Purpose | Follow relationships |
| API | `add_vertex`, `add_edge(u,v)`, `remove_edge(u,v)`, `neighbors(u)`, `in_neighbors(u)`, `degree(u)`, `bfs_depth(u, max_depth=2)`, `common_neighbors(u,v)` |
| Invariants | Edges stored both directions; `neighbors` returns list (stable order for tests) |
| Tests | TC-DSA-G-001…010 |

## 7. `server.middleware.trace_frame` [FR-060]

Pushes interaction frame with traceId (uuid4) into contextvar / TracedStructure stack; pops on response finish; emits enter/exit events.

## 8. `server.services.*`

See COMPONENT_DESIGN §2. Each service method: validate → structure/DB → emit → return DTO. Exceptions: `NotFound(404)`, `Conflict(409)`, `Validation(400)`, `Unauthorized(401)`.

## 9. `server.workers.*`

See COMPONENT_DESIGN §3. Contract: consume only from their TQueue; never block HTTP thread; must call structure methods (so traces fire).

## 10. `server.db`

| API | Notes |
|-----|-------|
| `get_conn()` | Single guarded SQLite connection |
| `init_schema()` | Executes `schema.sql` idempotent |
| `seed(n_users, n_tweets)` | Scripts wrapper idempotency: refuse if users exist unless `--reset` |

## 11. Flutter `api_client`

| Method | Endpoint |
|--------|----------|
| `signup/login` | POST /auth/* |
| `fetchTimeline()` | GET /timeline |
| `postTweet(text)` | POST /tweets |
| `follow(id)/unfollow(id)` | POST /users/{id}/follow|unfollow |
| `search(q)/suggest(q)` | GET |
| `trending()` | GET /trending |
| `suggestions()` | GET /suggestions |
| `uploadAvatar(bytes)` | POST /users/me/avatar |
| `profile(id)` | GET /users/{id} |

Errors: non-2xx → `ApiException(status, detail, traceId)`.

## 12. Tracer `ws_client`

- Connect `ws://localhost:4000/trace`
- On message: parse JSON → queue to UI thread (`root.after`)
- Reconnect: exponential backoff 0.5s → 5s max
- Malformed event: append to log pane as error, do not raise

## 13. Module dependency rules

```
tracer_gui ──(WS only)──► server
mobile ──(HTTP only)──► server
routes ──► services ──► core_dsa + db
workers ──► core_dsa + db
core_dsa ──► emitter only (no db, no fastapi)
```

Forbidden: `core_dsa` importing fastapi/sqlite; `mobile` importing python packages; circular service imports.
