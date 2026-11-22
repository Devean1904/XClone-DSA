# DEPLOYMENT_GUIDE.md — Local Deployment for Demo

**Model:** single-PC local hosting (ADR-001). No cloud.

## 1. Demo machine prerequisites

- Windows 10/11, Python 3.11+, Flutter SDK, Android emulator or physical phone + USB, g++ (Phase 10).  
- Free ports: 4000.  
- Optional: Docker (server-only containerization).

## 2. First-time deployment

| Step | Command / action |
|------|------------------|
| 1 | Clone or copy `E:\College\DSA 2` |
| 2 | `python -m venv .venv` + activate + `pip install -r requirements.txt` |
| 3 | `flutter doctor` → fix blockers |
| 4 | Create `.env` from `.env.example`; set `JWT_SECRET` |
| 5 | Start server: `uvicorn src.server.main:app --port 4000` |
| 6 | `python scripts/seed.py --users 50 --tweets 200` |
| 7 | Start Tracer: `python src/tracer_gui/console.py` → connect WS |
| 8 | Start app: `flutter run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000` |
| 9 | Run DEMO_SCRIPT smoke (steps 1–3) |

## 3. Physical phone deployment

1. Enable Developer options + USB debugging.  
2. Prefer: `adb reverse tcp:4000 tcp:4000` → use `BASE_URL=http://localhost:4000`.  
3. Or same Wi-Fi: `ipconfig` → LAN IPv4 → `BASE_URL=http://192.168.x.x:4000` + firewall inbound rule TCP 4000 Private.  
4. `flutter run -d <device-id> --dart-define=BASE_URL=...`.

## 4. Web deployment (Phase 9)

1. `flutter build web`.  
2. Serve `build/web` via `flutter run -d chrome` (dev) or `python -m http.server` (static).  
3. Ensure server CORS allows `http://localhost:<port>` (and 127.0.0.1).  
4. Open Chrome → full demo.

## 5. Optional Docker (server only)

```yaml
# docker-compose.yml sketch (Phase 8 optional)
services:
  api:
    build: .
    ports: ["4000:4000"]
    volumes: ["./x.db:/app/x.db", "./uploads:/app/uploads"]
```

Not required; native run is primary.

## 6. Day-of-demo checklist

- [ ] Battery/power plugged (PC + phone)  
- [ ] Emulator image pre-warmed or phone unlocked  
- [ ] Server started; seed loaded; Tracer WS green  
- [ ] Airplane mode test passed once  
- [ ] Backup: web build ready as fallback if phone fails  
- [ ] Screenshots/GIF of Tracer open for static explanation  
- [ ] `cpp_reference/demo.exe` built  

## 7. Rollback / stop

| Action | How |
|--------|-----|
| Stop server | Ctrl+C in uvicorn terminal |
| Stop Tracer | Close window |
| Stop app | Ctrl+C in flutter terminal |
| Full data reset | `python scripts/seed.py --reset` |
| App uninstall | emulator wipe or phone uninstall (data resets locally) |

## 8. Post-demo

- Export `x.db` backup if feedback requires preserving demo data.  
- Update CHANGELOG with any demo-day fixes.
