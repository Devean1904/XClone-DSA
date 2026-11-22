# MONITORING_AND_LOGGING.md — Observability for Demo

## 1. Philosophy

Demo-scale observability: **console logs + Tracer** are the monitoring. No Prometheus/Grafana (would contradict local/offline story).

## 2. Logging policy

| Source | Level default | Destination | Contains |
|--------|---------------|-------------|----------|
| FastAPI/uvicorn | INFO | stdout | requests, errors |
| App middleware | INFO | stdout | method, path, status, duration_ms, trace_id |
| Workers | INFO | stdout | job type, tweet_id, counts, errors |
| core_dsa | DEBUG (opt-in) | stdout | op summaries (already mirrored as WS events) |
| Tracer GUI | INFO | log pane + stdout | WS connect/disconnect, parse errors |
| Flutter | debugPrint | console | API errors with trace_id |

Env: `LOG_LEVEL=INFO|DEBUG`.

## 3. Structured log line (example)

```
2026-11-20T12:00:00Z INFO request method=POST path=/tweets status=202 dur_ms=12 trace_id=a1b2c3
2026-11-20T12:00:00Z INFO worker.fanout tweet_id=123 followers=45 batches=1 celeb=false
```

Rules: never log passwords, tokens, full JWT, or raw file bytes.

## 4. Metrics (manual / lightweight counters)

Optional in-process counters exposed at `GET /metrics` (debug only, Phase 8 stretch):

| Counter | Meaning |
|---------|---------|
| requests_total | HTTP count |
| trace_events_total | emitted events |
| fanout_jobs_total | processed jobs |
| queue_depth_{name} | current TQueue sizes |

Not required for demo acceptance.

## 5. Tracer as live debugger

- Primary "dashboard" during demo = Tracer panes.  
- Errors: workers emit event with `dsa.type` retained but `state.error` set; log pane color red.  
- Correlate user-visible failure → trace_id in error toast → filter log pane.

## 6. Health & readiness

| Endpoint | Use |
|----------|-----|
| GET /health | process up; schema_version |

No liveness watchdog needed (single process; human restarts).

## 7. Alerting

**None** (human-operated demo). If server dies: Tracer shows disconnect; app shows banner.

## 8. Log retention

Console session only. Optional file logging: `scripts/run_server.ps1 *>> server.log` for rehearsal — do not commit logs.

## 9. What NOT to add (v1)

ELK, Datadog, Sentry, crash analytics, remote log shipping — all require network/cloud; out of scope.
