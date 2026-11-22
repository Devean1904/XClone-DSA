# TROUBLESHOOTING.md — Common Problems and Fixes

## 1. Server

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| `uvicorn` not found | venv inactive | `.venv\Scripts\activate` |
| Port 4000 in use | stale process | `Get-NetTCPConnection -LocalPort 4000` → stop PID; or use another port + update clients |
| `GET /health` connection refused | server crashed | read terminal traceback; fix; restart |
| 500 on signup | DB locked/missing | check `x.db` exists; delete only if `--reset` intended; check traceback |
| 401 on all protected routes | missing/expired JWT | login again; check `Authorization` header format `Bearer …` |
| Events not on WS | emitter not wired or Tracer wrong URL | verify `/trace` connect; `LOG_LEVEL=DEBUG` |
| Workers not draining | thread not started in lifespan | check `main.py` startup hooks; restart |
| `foreign key constraint failed` | insert order | create user before tweets; enable `PRAGMA foreign_keys=ON` |

## 2. Android / emulator

| Symptom | Fix |
|---------|-----|
| `Connection refused` from app | Use `10.0.2.2` not `localhost` (emulator) |
| Works emulator, fails phone | Use LAN IP or `adb reverse tcp:4000 tcp:4000` |
| Phone timeout | Same Wi-Fi; Windows Firewall allow Python inbound TCP 4000 Private; `ipconfig` correct IP |
| `adb` not found | Android SDK platform-tools on PATH; `flutter doctor` |
| Emulator won't start | Enable VT-x in BIOS; cold boot emulator; update image |
| Flutter license errors | `flutter doctor --android-licenses` |

### Windows firewall rule (physical device / AC-F21-2)

1. Win+R → `wf.msc` → **Inbound Rules** → **New Rule…**
2. **Port** → TCP → **Specific local ports:** `4000`
3. **Allow the connection** → Profile: **Private** (uncheck Domain/Public for demo safety)
4. Name: `XClone-DSA API 4000` → Finish
5. Verify from phone browser: `http://<PC_LAN_IP>:4000/health` → `{"status":"ok"}`

Find PC LAN IP: `ipconfig` → IPv4 under Wi-Fi/Ethernet (e.g. `192.168.1.42`).
Emulator does **not** need this rule (uses `10.0.2.2` → host loopback).
`adb reverse` also does **not** need inbound LAN (USB tunnel).

### adb reverse (preferred physical-device path)

```powershell
adb devices                          # phone listed, authorized
adb reverse tcp:4000 tcp:4000        # phone:4000 → PC:4000
# App BASE_URL: http://localhost:4000
flutter run -d <device-id> --dart-define=BASE_URL=http://localhost:4000
# After unplug/replug: re-run adb reverse (not persistent).
```

## 3. Web

| Symptom | Fix |
|---------|-----|
| CORS error in console | Enable CORSMiddleware for origin `http://localhost:8080` (match exact port) |
| Blank white page | `flutter build web` errors — run `flutter build web -v`; check browser console |
| Avatar upload fails web | file_picker/image_picker web path; check multipart field name `file` |
| Mixed content / wrong port | BASE_URL must match served origin host:port |

## 4. Tracer GUI

| Symptom | Fix |
|---------|-----|
| Tkinter import error | use system Python with stdlib Tk; on some Linux `sudo apt install python3-tk` (demo is Windows) |
| Connect fails | server running? URL `ws://localhost:4000/trace`? firewall? |
| Events but no canvas update | check dsa.type handled in canvas router; see log pane for unknown types |
| GUI freezes during fan-out | throttle broken — verify 20 FPS scheduler; ring buffer 1000 |
| Reconnect storm | backoff implemented (0.5→5s); check ws_client |

## 5. Flutter build

| Symptom | Fix |
|---------|-----|
| pub get fails | network/proxy; retry; check pubspec syntax |
| analyze errors | fix before phase exit (rule) |
| APK build fails | Android SDK + licenses; enough disk |

## 6. C++ reference

| Symptom | Fix |
|---------|-----|
| g++ not found | MinGW-w64 / WSL; add to PATH |
| compile errors | match Python method names; C++17 flag |

## 7. Data issues

| Symptom | Fix |
|---------|-----|
| Empty timeline after follow | backfill limit 50; refresh; check celebrity threshold not hit |
| Search empty | IndexWorker ran? seed tweets reindex: `scripts/reindex.py` (Phase 4+) |
| Duplicate seed data | use `--reset` |
| Avatar 404 | file path mismatch; check `uploads/aa/bb`; restart after restore |

## 8. Demo-day emergency playbook

1. **Server down** → restart uvicorn; health check; Tracer reconnect.  
2. **Phone fails** → switch to Chrome web build (pre-built).  
3. **Emulator fails** → physical phone with adb reverse; else web.  
4. **Tracer fails** → keep app demo; show pre-recorded GIF/screenshots; restart Tracer.  
5. **Data weird** → `seed.py --reset` (fast, <10 s) and restart flow.  
6. **Total local disaster** → open `docs/` + explain architecture from diagrams (documentation package still demonstrates mastery).

## 9. Getting help

1. Read error + `trace_id`.  
2. Grep this file + KNOWN_BUGS.  
3. Check `PROJECT_STATE.md` blockers section.  
4. Record new issues here or in KNOWN_BUGS after fix.
