# Server, Web, Tracer & Mobile Start Guide

## 1. One-Click Launch (All 3 Services)
Double-click **`RUN_ALL.bat`** in the project root to launch the **Server**, **Web App**, and **Tracer GUI** in separate windows.

---

## 2. Manual Commands (PowerShell)

### Start Backend Server (PC + Emulator + Physical Phone)
```powershell
cd "E:\College\DSA 2"
.\.venv\Scripts\uvicorn.exe src.server.main:app --host 0.0.0.0 --port 4000
```
*(Optional helper with `adb reverse` + LAN IP printout: `powershell -ExecutionPolicy Bypass -File scripts\start_server.ps1`)*

### Start Web Application
```powershell
cd "E:\College\DSA 2"
.\.venv\Scripts\python.exe -m http.server 8080 --directory src\mobile\build\web
```
Open **`http://localhost:8080`** in your browser.

### Start Tracer GUI
```powershell
cd "E:\College\DSA 2"
.\.venv\Scripts\python.exe src\tracer_gui\console.py
```
Connects to **`ws://localhost:4000/trace`** (status dot turns green).

---

## 3. Android Emulator & Physical Phone

### Build Web Bundle
```powershell
cd "E:\College\DSA 2\src\mobile"
& "$env:LOCALAPPDATA\flutter\bin\flutter.bat" build web --dart-define=BASE_URL=http://localhost:4000
```

### Build Release APK for Physical Phone (Wi-Fi)
Replace `<YOUR_PC_IP>` with your PC's IPv4 from `ipconfig`:
```powershell
cd "E:\College\DSA 2\src\mobile"
& "$env:LOCALAPPDATA\flutter\bin\flutter.bat" build apk --release --dart-define=BASE_URL=http://<YOUR_PC_IP>:4000
```
Output: `src\mobile\build\app\outputs\flutter-apk\app-release.apk`

> **Windows Firewall (one-time, Admin PowerShell):**
> ```powershell
> New-NetFirewallRule -DisplayName "XClone FastAPI 4000" -Direction Inbound -LocalPort 4000 -Protocol TCP -Action Allow
> ```

### Build Release APK for Physical Phone (USB via `adb reverse`)
```powershell
cd "E:\College\DSA 2\src\mobile"
& "$env:LOCALAPPDATA\flutter\bin\flutter.bat" build apk --release --dart-define=BASE_URL=http://localhost:4000
adb install -r "build\app\outputs\flutter-apk\app-release.apk"
adb reverse tcp:4000 tcp:4000
```

### Run on Android Emulator
```powershell
cd "E:\College\DSA 2\src\mobile"
& "$env:LOCALAPPDATA\flutter\bin\flutter.bat" run -d emulator --dart-define=BASE_URL=http://10.0.2.2:4000
```

---

## 4. Reset to a Completely Empty Database (Real-Time Clean Slate)
1. Stop the server (`Ctrl+C`).
2. Delete `x.db`:
   ```powershell
   Remove-Item "E:\College\DSA 2\x.db" -ErrorAction SilentlyContinue
   ```
3. Restart the server — a fresh empty database is created automatically.
