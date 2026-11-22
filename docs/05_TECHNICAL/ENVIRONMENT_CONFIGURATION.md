# ENVIRONMENT_CONFIGURATION.md — Tools, Ports, Config

## 1. Toolchain (install in Phase 0 = TASK-001)

| Tool | Minimum | Recommended | Verify command |
|------|---------|-------------|----------------|
| OS | Windows 10/11 (primary) | same | — |
| Python | 3.11 | 3.12.x | `python --version` |
| pip | bundled | latest | `pip --version` |
| Flutter SDK | 3.16+ | latest stable | `flutter --version` |
| Dart | bundled w/ Flutter | — | `dart --version` |
| Android SDK / emulator | via cmdline-tools | API 34 image | `flutter doctor` |
| Git | 2.30+ | latest | `git --version` |
| g++ (Phase 10) | MinGW-w64 or WSL | same | `g++ --version` |
| Editor | VS Code | + Flutter/Python extensions | — |

Record **actual installed versions** here after TASK-001 (fill-in table):

| Tool | Installed version | Date verified |
|------|-------------------|---------------|
| Python | 3.14.7 (base `%LOCALAPPDATA%\Python\pythoncore-3.14-64` + `.venv`) | 2026-11-22 |
| Flutter | 3.50.1 stable (Dart 3.14.0, DevTools 2.61.0) at `%LOCALAPPDATA%\flutter` | 2026-11-22 |
| Android emulator API | SDK 36.0.0 · cmdline-tools 16111833 · licenses accepted | 2026-11-22 |
| Java | 21.0.12 LTS | 2026-11-22 |
| Git | 2.55.0.windows.3 | 2026-11-22 |
| Python packages (.venv) | fastapi 0.165.0 · uvicorn 0.54.0 · pytest 9.2.0 · httpx 0.28.1 · websockets 17.4 · python-multipart 0.0.34 | 2026-11-22 |

## 2. Ports and endpoints

| Resource | Value | Notes |
|----------|-------|-------|
| API + WS | `http://localhost:4000` / `ws://localhost:4000/trace` | single process |
| Flutter web dev | ephemeral (e.g. 8080/5xxx) | `flutter run -d chrome` |
| SQLite | `./x.db` | gitignored |
| Uploads | `./uploads/` | gitignored |

No other ports required.

## 3. Base URL matrix (client config)

| Runtime | Base URL | How selected |
|---------|----------|--------------|
| Android emulator | `http://10.0.2.2:4000` | `config/base_url.dart` default when `Platform.isAndroid && emulator` heuristic or build flavor |
| Physical device | `http://<PC_LAN_IP>:4000` | user-edited config or `--dart-define=BASE_URL=...` |
| USB + adb reverse | `http://localhost:4000` | after `adb reverse tcp:4000 tcp:4000` |
| Web on same PC | `http://localhost:4000` | config default for web |
| Tracer | `ws://localhost:4000/trace` | connect dialog default |

Recommended: `--dart-define=BASE_URL=http://10.0.2.2:4000` for builds (no code edit).

## 4. Environment variables / `.env`

| Var | Required | Default | Purpose |
|-----|----------|---------|---------|
| `JWT_SECRET` | prod-demo | random printed once | JWT signing |
| `XCLONE_DB` | no | `x.db` | DB path |
| `XCLONE_UPLOADS` | no | `uploads` | upload root |
| `CELEBRITY_THRESHOLD` | no | `1000` | ADR-012 |
| `TRACE_BIND` | no | `127.0.0.1` | WS bind |
| `LOG_LEVEL` | no | `INFO` | logging |

`.env.example` (committed) lists keys without values. Real `.env` gitignored.

## 5. Flutter configuration

- `pubspec.yaml` dependencies (Phase 6): `http` or `dio`, `image_picker`, `file_picker`, `provider`, `flutter_secure_storage` (or `shared_preferences` for demo JWT).
- Web: enable `--web-port=8080` optional fixed port for CORS allowlist.
- Android `minSdk`: Flutter default (21+ acceptable; document actual after create).

## 6. Windows firewall (physical device)

Allow inbound TCP 4000 for `python.exe` on Private network. Steps in TROUBLESHOOTING.md §2
(“Windows firewall rule”). Summary: `wf.msc` → Inbound → New Rule → Port TCP 4000 →
Allow → Private → name `XClone-DSA API 4000`.

| Path | Needs firewall? | Command / URL |
|------|-----------------|---------------|
| Emulator | No | `http://10.0.2.2:4000` |
| USB + adb reverse | No | `adb reverse tcp:4000 tcp:4000` → `http://localhost:4000` |
| Same Wi-Fi phone | **Yes** (TCP 4000 Private) | `http://<PC_LAN_IP>:4000` |

Verify: phone browser opens `http://<PC_LAN_IP>:4000/health` → `{"status":"ok"}`.

**Demo-day note (AC-F21):** airplane mode ON after install must not break the
local loop (server + emulator/Tracer run on PC; no WAN required). Re-test once
before the panel.

## 7. Proxy / offline

- After installs, demo requires **no** internet.
- If corporate proxy blocks pip: document mirror in local notes (do not commit credentials).

## 8. Verification checklist (paste results into PROJECT_STATE)

```
python --version        → Python 3.14.7
flutter --version       → Flutter 3.50.1 • channel stable • Dart 3.14.0
flutter doctor          → [√] Flutter · [√] Windows Version · [√] Android toolchain (SDK 36.0.0)
                          [X] Chrome (Phase 9 only — install or set CHROME_EXECUTABLE)
                          [!] Visual Studio C++ components (Windows desktop out of scope)
                          [√] Connected device (2) · [√] Network resources
uvicorn --version       → Running uvicorn 0.54.0 with CPython 3.14.7 on Windows
pytest --version        → pytest 9.2.0
GET /health             → 200 {"status":"ok"}
flutter analyze         → No issues found (src/mobile)
```
