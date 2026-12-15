Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "  DIAGNOSE AI - Intelligent Spam Detection Web Server" -ForegroundColor Cyan
Write-Host "  Detect Spam. Stay Secure." -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
Write-Host ""

$pythonExe = "C:\Users\aarav\AppData\Local\Python\pythoncore-3.14-64\python.exe"
if (-not (Test-Path $pythonExe)) {
    $pythonExe = "python"
}

Write-Host "Starting Flask Server at http://127.0.0.1:5000/ ..." -ForegroundColor Green
Write-Host "Opening your browser to http://127.0.0.1:5000/ ..." -ForegroundColor Yellow

Start-Sleep -Seconds 1
Start-Process "http://127.0.0.1:5000/"

& $pythonExe app.py
