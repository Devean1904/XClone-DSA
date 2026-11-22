# TECH_STACK.md — Technology Stack Reference

| Layer | Choice | Version target | Why | Rejected |
|-------|--------|----------------|-----|----------|
| Mobile client | Flutter + Dart | Flutter 3.x stable | Android first + web port same code (ADR-002) | Native Kotlin (double UI), React Native (JS), Kivy |
| Web client | Flutter Web | same | `flutter build web` | Separate HTML/JS |
| Backend | Python + FastAPI | 3.11+ / fastapi ≥0.110 | OOP, WS, Swagger, async | Node/TS, Spring Boot |
| ASGI server | Uvicorn | ≥0.29 | standard FastAPI host | — |
| DSA core | Pure Python classes | — | Self-written + instrumented (ADR-003) | Redis, NetworkX |
| Job pipeline | threading + TQueue | stdlib | Visible Queue demo (ADR-005) | Celery, RabbitMQ |
| Database | SQLite | stdlib sqlite3 | zero-ops (ADR-004) | MySQL, Postgres |
| Realtime trace | WebSocket | websockets pkg | push to Tracer | polling |
| Tracer GUI | Tkinter | stdlib | GUI program, zero install (ADR-007) | PyQt, web dashboard |
| Auth | JWT HS256 | pyjwt or hand-rolled | stateless demo | OAuth providers |
| Password | PBKDF2-HMAC-SHA256 | hashlib, ≥100k iters | stdlib security | bcrypt (extra dep) |
| HTTP client (Flutter) | http or dio | pub | simple REST | — |
| Image pick | image_picker | pub | avatar | — |
| File pick (web) | file_picker | pub | web avatar fallback | — |
| State mgmt | provider / setState | pub | simple screens | riverpod (overkill) |
| Tests (server) | pytest + httpx | ≥8 | ASGI TestClient | — |
| Tests (Flutter) | flutter test | SDK | widget tests | — |
| C++ mirror | g++ C++17 | system | viva | — |
| Lint Python | ruff or flake8 | optional | standards | — |
| Lint Dart | `flutter analyze` | SDK | standards | — |

## Runtime topology

| Process | Command (planned) | Port |
|---------|-------------------|------|
| API + workers + WS | `uvicorn src.server.main:app --port 4000` | 4000 |
| Tracer | `python src/tracer_gui/console.py` | — (WS client) |
| Android | `flutter run` (emulator) | talks to 4000 |
| Web | `flutter run -d chrome` / static host | 4000 CORS |

## Platform support matrix

| Target | v1 | Notes |
|--------|----|-------|
| Windows PC server | Yes (primary) | demo machine |
| Android emulator/device | Yes | Phase 6/8 |
| Chrome web | Yes | Phase 9 |
| Linux/macOS server | Should work | paths kept POSIX-friendly |
| iOS | No | out of scope |

## Version pinning policy

- Phase 0 installs latest stable Flutter + Python 3.11/3.12; record exact versions in ENVIRONMENT_CONFIGURATION.md verification log.
- `requirements.txt`: lower bounds initially; lock with `pip freeze` after first green pytest (store `requirements.lock` optional).
- `pubspec.yaml`: caret constraints; commit lockfile `pubspec.lock`.
