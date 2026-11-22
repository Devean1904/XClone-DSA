# TEST_STRATEGY.md — Testing Approach

## 1. Goals

1. Prove complexity-correct behavior of the five structures (unit level).  
2. Prove API contracts and DSA wiring (integration level).  
3. Prove the 10-step defense demo (system/E2E manual + scripted checks).  
4. Keep the suite fast enough to run on every task (< 60 s target).

## 2. Test pyramid

```
        / E2E manual demo (10 steps, emulator+web) \         ← few, phase 8/9
       /  API integration (httpx/ASGI)              \        ← medium
      /   Flutter widget tests                        \       ← medium
     /    Unit tests: core_dsa + services pure logic   \     ← many
```

## 3. Layers

| Layer | Tool | Scope | Owner tasks |
|-------|------|-------|-------------|
| Unit DSA | pytest | TQueue, TStack, Trie, AVL, Graph, emitter | TASK-002 |
| Unit services | pytest | validation, snowflake, path shard, merge logic | TASK-005–008 |
| API integration | pytest + httpx ASGI | all routes, auth, 4xx paths | TASK-004–008 |
| Trace contract | pytest | schema fields, ring buffer, batching hooks | TASK-002/004/011 |
| Flutter unit/widget | flutter test | undo stack, api client mocks, widgets | TASK-009 |
| Tracer | pytest (headless logic) + manual GUI | draw pure functions, throttle | TASK-011 |
| C++ | manual compile+run | TASK-014 |
| E2E | DEMO_SCRIPT checklist | TASK-010/012/013 |

## 4. Non-functional testing

| NFR | How tested |
|-----|------------|
| NFR-001 latency | Manual stopwatch / simple timing middleware log at seed scale (record in TEST_PLAN) |
| NFR-002 autocomplete | Timing log optional; complexity proven by unit tests |
| NFR-004 cap | Unit: enqueue 801 → len 800 |
| NFR-007 security | TC-AUTH hash/401 tests; git grep for secrets in audit |
| NFR-009 demo usability | Second person run-through (AC-F24-1) |

## 5. Coverage policy

- core_dsa: every public method ≥ 1 happy + 1 edge test (target ~100% lines).  
- Routes: each FR with test IDs covered.  
- No coverage gate tooling required v1 (optional pytest-cov report).

## 6. Regression policy

- Run full `pytest` before every phase exit and before demo day.  
- `flutter test` + `flutter analyze` after Phase 6+.  
- Failed test = task not DONE (AGENTS.md rule 2).

## 7. Test data

- Fixtures: in-memory SQLite (`:memory:`) for API tests; no shared x.db.  
- Seed script separate for demos (not for unit tests).  
- Deterministic snowflake tests: inject clock.

## 8. Environments

| Env | Purpose |
|-----|---------|
| Local dev | pytest on demand |
| CI (optional) | push → pytest (+ analyze) |
| Demo machine | full E2E checklist |

## 9. Entry/exit criteria

**Task entry:** AC written in tracker.  
**Task exit:** related TCs green + continuity updated.  
**Phase exit:** all phase TCs green + ACCEPTANCE items checked.  
**Release:** TEST_PLAN full run signed off.
