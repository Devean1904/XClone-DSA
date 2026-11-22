# BUILD_GUIDE.md — Building Each Artifact

## 1. Server (Python) — no compile step

```powershell
cd "E:\College\DSA 2"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
# run
uvicorn src.server.main:app --port 4000
# tests
pytest -q
```

**Artifact:** runnable process (not a binary). Optional: `scripts/run_server.ps1`.

## 2. Tracer GUI

```powershell
.venv\Scripts\activate
python src/tracer_gui/console.py
```

Optional packaging (Phase 10, optional): `pyinstaller --onefile src/tracer_gui/console.py` — not required for demo.

## 3. Android APK (Phase 6+)

```powershell
cd src/mobile
flutter pub get
# debug run on emulator
flutter run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000
# release APK
flutter build apk --debug
# output: build/app/outputs/flutter-apk/app-debug.apk
```

Requires: Flutter SDK, Android SDK, license accepted (`flutter doctor --android-licenses`).

## 4. Flutter Web (Phase 9+)

```powershell
cd src/mobile
flutter build web --dart-define=BASE_URL=http://localhost:4000
# output: build/web/
```

Serve locally (any static server), e.g.:

```powershell
# option A: flutter dev server
flutter run -d chrome --dart-define=BASE_URL=http://localhost:4000
# option B: serve build
python -m http.server 8080 --directory build\web
```

Server must allow CORS for the web origin (Phase 9 code).

## 5. C++ reference (Phase 10)

```powershell
cd cpp_reference
g++ -std=c++17 -Wall -Wextra main.cpp -o demo.exe
.\demo.exe
```

## 6. Documentation ZIP

```powershell
# from project root (docs + continuity files, exclude heavy dirs)
Compress-Archive -Path README.md,AGENTS.md,PROJECT_STATE.md,AI_HANDOVER.md,NEXT_TASK.md,CHANGELOG.md,FEATURE_MATRIX.md,IMPLEMENTATION_PLAN.md,DOCUMENTATION_INDEX.md,DOCUMENTATION_AUDIT.md,UNIVERSAL_AI_PROMPT.md,docs -DestinationPath XClone-DSA_Documentation.zip -Force
```

(Already generated at bootstrap; regenerate after doc updates.)

## 7. Full demo bundle (Phase 10 script idea)

`scripts/package_demo.ps1`:
1. `pytest -q`  
2. `flutter analyze && flutter test`  
3. `flutter build apk --debug`  
4. `flutter build web`  
5. Copy outputs + DEMO_SCRIPT + README into `dist/`

## 8. Build troubleshooting

| Error | Fix |
|-------|-----|
| flutter command not found | restart terminal after SDK install; check PATH |
| Android licenses | `flutter doctor --android-licenses` |
| uvicorn not found | activate `.venv` |
| port 4000 in use | `Get-NetTCPConnection -LocalPort 4000` → kill old process |
| g++ not found | install MinGW-w64 or use WSL |
