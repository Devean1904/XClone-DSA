# DEPENDENCY_REGISTER.md — All Dependencies

## 1. Python (`requirements.txt` — Phase 0 baseline)

| Package | Version constraint | Used by | Purpose | License |
|---------|-------------------|---------|---------|---------|
| fastapi | >=0.110 | server | HTTP framework | MIT |
| uvicorn[standard] | >=0.29 | server | ASGI + WS | MIT |
| python-multipart | >=0.0.9 | server | avatar upload | MIT |
| websockets | >=12.0 | server (via uvicorn) | /trace | BSD |
| httpx | >=0.27 | tests | ASGI client | BSD |
| pytest | >=8.0 | tests | unit/API tests | MIT |
| pyjwt | >=2.8 | server | JWT (optional if hand-rolled) | MIT |

Optional later: `pytest-cov`, `ruff`.  
**Not used (explicitly rejected):** celery, redis, networkx, sqlalchemy (keep raw sqlite3), flask.

## 2. Dart (`pubspec.yaml` — Phase 6 baseline)

| Package | Purpose | Phase |
|---------|---------|-------|
| flutter SDK | UI | 6 |
| http or dio | REST | 6 |
| image_picker | avatar (Android) | 6 |
| file_picker | avatar (web) | 9 (add earlier if testing) |
| provider | light state | 6 |
| shared_preferences or flutter_secure_storage | JWT persistence | 6 |

Rejects: heavy路由/state frameworks (go_router optional only if needed).

## 3. System tools

| Tool | Phase | Notes |
|------|-------|-------|
| Android SDK + emulator | 6, 8 | via `flutter doctor` |
| g++ C++17 | 10 | cpp_reference |
| Git | 0 | version control |
| (Optional) Docker | 0/8 | server packaging only |

## 4. Native/Flutter platform notes

- `image_picker` requires Android permissions handling (read media) — implement Phase 6.
- Web upload uses browser file input — CORS must allow multipart (Phase 9).

## 5. Version update policy

1. Never upgrade mid-phase without re-running full `pytest` + demo smoke.
2. Record upgrades in CHANGELOG.
3. Prefer lockfiles: `pubspec.lock` committed; optional `requirements.lock`.

## 6. Supply-chain risk (demo context)

Small surface; all major packages. `pip audit` optional informational in CI. No npm/yarn (no Node stack).

## 7. License compliance

All selected licenses (MIT/BSD/Apache-2.0/Flutter) permit academic use; no copyleft conflicts expected. If adding GPL package later → require ADR approval.
