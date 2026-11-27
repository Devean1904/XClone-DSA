# Run server on all network interfaces (0.0.0.0:4000)
# Enables:
# 1. PC / Web Browser -> http://localhost:4000 or http://127.0.0.1:4000
# 2. Android Emulator -> http://10.0.2.2:4000
# 3. USB Physical Phone -> http://localhost:4000 (with adb reverse)
# 4. Wi-Fi Physical Phone -> http://<YOUR_PC_IP>:4000

$ErrorActionPreference = "Continue"

# Setup adb reverse if any device is connected via USB
if (Get-Command adb -ErrorAction SilentlyContinue) {
    Write-Host "Checking for USB connected devices..." -ForegroundColor Cyan
    adb reverse tcp:4000 tcp:4000 2>$null
    if ($LASTEXITCODE -eq 0) {
        Write-Host "-> ADB reverse enabled! USB physical phone can connect via http://localhost:4000" -ForegroundColor Green
    }
}

# Find local IPv4 address for Wi-Fi phone access
$ips = (Get-NetIPAddress -AddressFamily IPv4 | Where-Object { $_.IPAddress -notlike "127.*" -and $_.IPAddress -notlike "169.254.*" }).IPAddress
Write-Host "`nServer is starting on 0.0.0.0:4000`n" -ForegroundColor Green
Write-Host "Connection Endpoints:" -ForegroundColor Yellow
Write-Host " - PC Web / Desktop:    http://localhost:4000"
Write-Host " - Android Emulator:    http://10.0.2.2:4000"
Write-Host " - USB Phone (ADB):     http://localhost:4000"
if ($ips) {
    foreach ($ip in $ips) {
        Write-Host " - Wi-Fi Phone:         http://${ip}:4000"
    }
}
Write-Host ""

& ".\.venv\Scripts\uvicorn.exe" src.server.main:app --host 0.0.0.0 --port 4000
