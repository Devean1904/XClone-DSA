# INTEGRATIONS.md — External and Internal Integrations

## 1. External integrations (runtime)

**None required.** The demo runs fully offline after SDK/package installation.

| Category | Used? | Notes |
|----------|-------|-------|
| Third-party APIs (auth, CDN, S3) | No | Local disk + JWT |
| Message brokers | No | In-process TQueue (ADR-005) |
| Cloud services | No | ADR-001 |
| Analytics/telemetry | No | — |

## 2. Development-time dependencies (network once)

| Dependency | Purpose | Where declared |
|------------|---------|----------------|
| pip packages | fastapi, uvicorn, multipart, websockets, pytest, httpx, pyjwt | requirements.txt |
| Flutter SDK + pub packages | http/dio, image_picker, file_picker, provider, flutter_secure_storage/localstorage | pubspec.yaml (Phase 6) |
| Android SDK | build APK | flutter doctor |
| g++ | cpp_reference build (Phase 10) | system |

Pin strategy: lock exact versions in Phase 0 after first successful install; record in DEPENDENCY_REGISTER.

## 3. Internal integrations (in-process)

```mermaid
flowchart LR
  R[routes] --> S[services]
  S --> D[core_dsa]
  S --> DB[(sqlite)]
  W[workers] --> D
  W --> DB
  D --> E[TraceEmitter]
  M[middleware] --> E
  E --> WS[WS hub /trace]
  S --> FS[(uploads)]
```

Contracts: MODULE_SPECIFICATIONS.md. No direct route→worker calls; communication via TQueue only.

## 4. Client ↔ server integration

| Client | Protocol | Auth | Content type |
|--------|----------|------|--------------|
| Android/Web | HTTP/1.1 REST | Bearer JWT | application/json; multipart for avatar |
| Tracer | WebSocket | none (localhost trust) | application/json events |

Base URL configuration matrix: ENVIRONMENT_CONFIGURATION.md §3.

## 5. WebSocket `/trace` integration contract

- **Direction:** server → Tracer only (Tracer sends nothing in v1; optional `{"type":"hello"}` ignored).
- **Payload:** TraceEvent schema version 1 (API_DOCUMENTATION.yaml).
- **Backpressure:** if client slow, server may drop oldest (log once); never block workers.

## 6. Filesystem integration

| Path | Writer | Reader |
|------|--------|--------|
| `uploads/<aa>/<bb>/<file>` | MediaService | Profile URL serving route `GET /uploads/...` |
| `x.db` | all services via db module | same |
| `.env` | developer | app startup |

## 7. CI/CD integration (Phase 10+ optional)

`.github/workflows/ci.yml`: on push → pytest + (optional) `flutter analyze`. No deploy stage (local hosting). See CI_CD_SPECIFICATION.

## 8. Failure modes at integration boundaries

| Boundary | Failure | Handling |
|----------|---------|----------|
| REST client → API | Server down | Flutter error state + retry; Tracer log shows disconnect |
| API → WS clients | No Tracer connected | Events still ring-buffered; no error to end users |
| Worker → DB | SQLITE_BUSY | Retry with backoff 50 ms ×3; then error event |
| Upload → disk | Permission denied | 500 + traceId; message to TROUBLESHOOTING |

## 9. Future integrations (explicitly deferred)

Push notifications, S3-compatible storage, Redis cache, OAuth providers, CDN — none scheduled for v1.
