# PERFORMANCE_REQUIREMENTS.md — Measurable Performance Targets

Environment baseline: demo PC (typical student laptop, 8+ GB RAM), SQLite local, seed scale 50 users / 200 tweets, localhost. Measure after Phase 8; fill TEST_PLAN §6 table.

## 1. Latency targets (NFR mapping)

| ID | Operation | Metric | Target | Source NFR |
|----|-----------|--------|--------|------------|
| P-01 | GET /timeline | p95 | ≤ 200 ms | NFR-001 |
| P-02 | GET /suggest | p95 | ≤ 50 ms | NFR-002 |
| P-03 | POST /tweets → 202 | p95 | ≤ 100 ms | (implied) |
| P-04 | POST /auth/login | p95 | ≤ 300 ms (PBKDF2 cost) | — |
| P-05 | POST /users/{id}/follow | p95 | ≤ 150 ms | — |
| P-06 | Trace event → Tracer canvas | e2e | ≤ 200 ms post-batch | NFR-003 |
| P-07 | Tracer sustained redraw | rate | ≤ 20 FPS | FR-065 |
| P-08 | Cold start server → /health 200 | wall | ≤ 3 s | — |

## 2. Throughput targets (demo scale)

| Metric | Target |
|--------|--------|
| Concurrent app users (demo) | ≤ 3 (emulator + web + tests) |
| Tweet pipeline drain (seed fan-out) | < 2 s for ≤ 1000 queue ops |
| WS events burst | Survive 5k events/s burst without blocking workers (drop allowed per INTEGRATIONS) |

## 3. Capacity / limits (functional caps)

| Limit | Value | Enforced by |
|-------|-------|-------------|
| Timeline queue | 800 | TQueue evict |
| Tweet text | 280 | API validation |
| Avatar size | 2 MB | MediaService |
| Autocomplete results | 10 | suggest limit |
| Trending list | 10 | top_k |
| Tracer ring buffer | 1000 | TraceEmitter |
| Tracer canvas nodes | 30 | snapshot caps |
| Backfill on follow | 50 | SocialGraphService |

## 4. Resource budgets

| Resource | Budget |
|----------|--------|
| Server RSS (demo) | < 500 MB (structures + caches tiny at seed) |
| SQLite file (seed) | < 10 MB |
| Tracer CPU | idle < 5% one core; during demo < 25% |
| Uploads disk | < 100 MB for demo assets |

## 5. Complexity performance expectations (educational)

These are *algorithmic* guarantees tested by unit tests, not wall-clock:

| Op | Expected class | Test |
|----|----------------|------|
| Queue enqueue/dequeue/peek | O(1) | TC-DSA-Q-* |
| Stack push/pop | O(1) | TC-DSA-S-* |
| Trie insert/search/prefix | O(len) | TC-DSA-T-* |
| AVL upsert / top_k | O(log n) / O(log n + k) | TC-DSA-A-* |
| Graph edge ops | O(1) | TC-DSA-G-001/002 |
| Graph neighbors | O(deg) | TC-DSA-G-004 |
| 2-hop BFS | O(deg²) typical, O(V+E) worst | TC-DSA-G-006 |

## 6. Measurement method (Phase 8)

1. Middleware logs `t_start`, `t_end` per request (DEBUG level) or simple `time.perf_counter` wrapper.  
2. Run 20 requests per endpoint (curl loop or pytest-benchmark optional).  
3. Compute p50/p95 manually or paste raw times into TEST_PLAN §6.  
4. If target missed: profile before optimizing (likely PBKDF2 iterations, DB missing index, or Tracer redraw — not DSA complexity).

## 7. Performance non-goals

- No horizontal scaling, caching CDN, read replicas (ADR-008).  
- No load tests at 1000 RPS.  
- No GPU/ML latency budgets.

## 8. Tunability knobs (documented)

| Knob | Default | Effect |
|------|---------|--------|
| CELEBRITY_THRESHOLD | 1000 | fan-out cost vs fan-in merge |
| PBKDF2 iterations | 100000 | login latency vs security |
| timeline limit query | 40 | payload size |
| worker batch size | 100 followers | fan-out smoothness |
| tracer batch ms | 50 (20 FPS) | UI smoothness vs lag |
