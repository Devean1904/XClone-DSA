# DEVELOPMENT_GUIDE.md — How to Build This Project

## 1. Repository layout (target after Phase 0)

```
E:\College\DSA 2\
├── src/
│   ├── core_dsa/
│   │   ├── __init__.py
│   │   ├── base.py          # TracedStructure
│   │   ├── emitter.py       # TraceEmitter + TraceEvent
│   │   ├── queue.py         # TQueue
│   │   ├── stack.py         # TStack
│   │   ├── trie.py          # Trie
│   │   ├── avl.py           # AVLTree
│   │   └── graph.py         # Graph
│   ├── server/
│   │   ├── main.py          # app factory, middleware, WS
│   │   ├── config.py        # env + constants (CELEBRITY_THRESHOLD=1000)
│   │   ├── errors.py
│   │   ├── routes/          # auth.py users.py tweets.py timeline.py search.py trending.py trace.py
│   │   ├── services/        # auth_svc.py tweet_svc.py timeline_svc.py graph_svc.py search_svc.py trending_svc.py media_svc.py
│   │   ├── workers/         # ingest.py fanout.py index.py trending.py
│   │   ├── db/              # connection.py schema.sql migrations/
│   │   └── ids.py           # snowflake
│   ├── tracer_gui/
│   │   ├── console.py
│   │   ├── ws_client.py
│   │   ├── throttle.py
│   │   ├── panes/
│   │   └── draw/
│   └── mobile/              # flutter project (flutter create)
├── cpp_reference/
├── tests/
│   ├── test_dsa/            # TC-DSA-*
│   ├── test_api/            # TC-AUTH, TC-TWEET, ...
│   └── test_trace/
├── scripts/                 # seed.py, reindex.py, run_dev.ps1
├── assets/wireframes/
└── docs/
```

## 2. Dev loop (server)

```powershell
cd "E:\College\DSA 2"
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn src.server.main:app --reload --port 4000
# another terminal
pytest -q
```

## 3. Dev loop (Flutter)

```powershell
cd src/mobile
flutter pub get
flutter run -d emulator      # BASE_URL 10.0.2.2 via dart-define
flutter test
flutter analyze
```

## 4. Dev loop (Tracer)

```powershell
python src/tracer_gui/console.py
# connect dialog → ws://localhost:4000/trace
```

## 5. Implementation order (enforce)

1. TASK-001 … as in TASK_TRACKER.md — **do not skip ahead**.  
2. Within a task: tests first or alongside; trace events mandatory for structure ops.  
3. After task: update continuity files (AGENTS.md protocol).

## 6. Coding patterns to copy

### Route pattern
```python
@router.post("/tweets", status_code=202)
def post_tweet(body: TweetIn, user: User = Depends(current_user)):
    return tweet_service.create(user.id, body.text)  # emits traces inside
```

### Service → structure pattern
```python
self.timeline_q[user_id].enqueue(tweet_id, evict_if_full=800)
```

### Worker pattern
```python
def run():
    while True:
        job = ingest_queue.dequeue()   # blocks; traced
        ...
```

## 7. Debugging tips

| Symptom | Check |
|---------|-------|
| WS no events | TraceEmitter wired in main.py? structures constructed with emitter? |
| Emulator 404/connection | BASE_URL 10.0.2.2 not localhost |
| Phone timeout | Firewall port 4000; same Wi-Fi; `adb reverse` |
| Timeline empty | Follow someone; seed users; queue init on signup |
| AVL test fail | Print heights; verify rotation cases LR/RL |

## 8. Definition of done (project)

All M-priority AC in ACCEPTANCE_CRITERIA pass; demo script green on Android **and** web; Tracer live; cpp builds; audit passes; PROJECT_STATE shows Phase 10 complete.
