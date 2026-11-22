# COMPONENT_DESIGN.md — Internal Design of Components

## 1. core_dsa (Python package)

### 1.1 TracedStructure (base class)

```python
class TracedStructure(ABC):
    def __init__(self, name: str, emitter: TraceEmitter): ...
    def _op(self, op: str, best: str, avg: str, worst: str,
            why: str, state: dict) -> None: ...
    @abstractmethod
    def snapshot(self) -> dict: ...
```

**Invariants:** every public mutating/query method calls `_op` exactly once after success; `snapshot()` is read-only and JSON-serializable; no I/O except via emitter.

### 1.2 TQueue

| Item | Design |
|------|--------|
| Storage | `collections.deque` (or list with head index) |
| Methods | `enqueue(x)`, `dequeue()`, `peek()`, `size()`, `snapshot()` |
| Cap | Optional `maxlen` semantics: reject or evict-oldest (timeline uses evict) |
| Complexity | O(1) all ops |
| State | `{size, head, tail_preview[:10]}` |

### 1.3 TStack

| Methods | `push(x)`, `pop()`, `peek()`, `size()`, `snapshot()` |
| Storage | `list` |
| State | `{size, top_preview}` |

### 1.4 Trie

| Item | Design |
|------|--------|
| Node | `{children: dict[str, Node], posting: list[int], is_end, word?}` |
| Methods | `insert(word, tweet_id)`, `search(word)`, `prefix_search(prefix, limit=10)`, `snapshot(max_depth=6)` |
| Complexity | O(len) insert/search/prefix |
| Limits | Snapshot truncates depth/branch for GUI safety |

### 1.5 AVLTree

| Item | Design |
|------|--------|
| Node | `{key, score, height, left, right}` — key = topic string; scores numeric |
| Methods | `upsert(topic, score)`, `top_k(k)`, `delete?` (optional), `snapshot()` |
| Invariants | Balance factor ∈ {-1,0,1}; rotations: LL, RR, LR, RL |
| Trace | Emit `rotate` events with rotation type in `state` |
| Complexity | O(log n) upsert; top_k O(log n + k) |

### 1.6 Graph

| Item | Design |
|------|--------|
| Storage | `dict[int, set[int]]` for `out` (following) and `in` (followers) |
| Methods | `add_vertex(u)`, `add_edge(u,v)`, `remove_edge(u,v)`, `neighbors(u)`, `degree(u)`, `bfs_2hop(u)`, `common_neighbors(a,b)`, `snapshot(vertex_ids=None)` |
| Celebrity flag | Stored externally on user row; graph stores edges only |
| Complexity | edge ops O(1); neighbors O(deg); bfs_2hop O(deg²) typical / O(V+E) worst |
| Snapshot | Only touched subgraph, cap 30 nodes |

### 1.7 TraceEmitter

```python
@dataclass
class TraceEvent:
    trace_id: str; ts: float; interaction: str
    endpoint: str; block_id: str; code_snippet: str
    dsa: dict  # type, op, best, avg, worst, why
    state: dict
```

- In-memory ring buffer (1000) + WebSocket broadcast.
- Async-safe: `asyncio.Queue` bridge from sync worker threads (call `loop.call_soon_threadsafe`).
- Batch sender optional (max 10 events/tick).

## 2. Server services

### AuthService
- `signup(handle, name, password)` → validate → hash → insert → init graph+queues → JWT  
- `login(...)` → verify → JWT  
- Depends: users table, TraceEmitter (frames), core Graph/Queue factories.

### TweetService
- `create(author_id, text)` → snowflake id → enqueue ingest job → 202  
- Validation: length, auth.

### TimelineService
- `get_home(user_id, limit=40)` → peek queue → celebrity fan-in → merge by id desc → hydrate.

### SocialGraphService
- `follow`, `unfollow`, `suggestions`, `degrees`.

### SearchService
- `search(q)`, `suggest(q)` → Trie.

### TrendingService
- `top(k=10)` → AVL.

### MediaService
- `save_avatar(user_id, file)` → shard path → write → update row.

## 3. Workers

| Worker | Loop | Jobs | Structure ops |
|--------|------|------|---------------|
| IngestWorker | while True: job=ingest_q.dequeue() | validate, store tweet, enqueue fanout+index+trending deltas | Q enqueue/dequeue |
| FanoutWorker | … | followers batches; celebrity check; append timelines | G.neighbors, Q.enqueue |
| IndexWorker | … | tokenize → Trie.insert; topic → AVL.upsert | T, T |
| TrendingWorker | … | merge deltas → AVL scores | T |

Job payloads: plain dicts (JSON-serializable) e.g. `{"tweet_id": …, "author_id": …, "text": …}`.

## 4. Flutter client modules

| Module | Responsibility |
|--------|----------------|
| `config/base_url.dart` | Environment switch (emulator/LAN/web) |
| `api/api_client.dart` | HTTP + JWT attach + error mapping |
| `models/` | User, Tweet, Trend (immutable classes) |
| `state/` | Simple ChangeNotifier: auth, feed, undo stack |
| `screens/` | Nine screens per SCREEN_SPECIFICATIONS |
| `widgets/` | TweetCard, AvatarView, SuggestionCard (COMPONENT_LIBRARY) |

## 5. Tracer GUI modules

| Module | Responsibility |
|--------|----------------|
| `console.py` | Tk root, panes layout, main loop |
| `ws_client.py` | websockets client, reconnect, parse TraceEvent |
| `panes/log_pane.py` | Listbox + filter by traceId |
| `panes/code_pane.py` | Text + tag highlight + Python/C++ toggle |
| `panes/canvas_pane.py` | Canvas router → draw modules |
| `panes/complexity_pane.py` | Labels for best/avg/worst/why |
| `draw/{queue,stack,trie,avl,graph}_draw.py` | Pure functions: state dict → canvas items |
| `throttle.py` | ≤ 20 FPS scheduler, ring buffer 1000 |

## 6. Interface contracts (internal)

| From → To | Contract |
|-----------|----------|
| routes → services | Python calls, exceptions → HTTP mapping table |
| services → core_dsa | Structure method signatures above |
| services → workers | `TQueue.enqueue(dict)` |
| workers → emitter | `_op` via structures; direct `emitter.emit` for stage markers |
| emitter → Tracer | WebSocket JSON = TraceEvent schema (API_DOCUMENTATION) |
| Flutter → API | REST paths = API_DOCUMENTATION paths |

## 7. Error handling policy

| Layer | Policy |
|-------|--------|
| routes | Map domain exceptions → 4xx/5xx + `{"detail", "trace_id"}` |
| workers | Log + requeue once on transient failure; drop with error event after 1 retry |
| Flutter | User-visible toast on 4xx; retry button on 5xx |
| Tracer | Never crash on bad event; show in log pane |
