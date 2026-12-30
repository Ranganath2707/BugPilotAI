$ErrorActionPreference = "Stop"

Set-Location $PSScriptRoot

$python = Join-Path $PSScriptRoot "venv\Scripts\python.exe"

if (-not (Test-Path $python)) {
    throw "Python virtual environment not found."
}

if (-not (Test-Path "frontend\dist\index.html")) {
    throw "Frontend build missing. Run npm run build."
}

$ports = @(8000, 8001)

foreach ($port in $ports) {
    if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
        throw "Port $port is already in use. Stop the existing server first."
    }
}

Write-Host "Starting BugPilot AI..." -ForegroundColor Cyan

Start-Process -FilePath $python `
    -ArgumentList "-m http.server 8000 --bind 127.0.0.1 --directory demo_apps" `
    -WorkingDirectory $PSScriptRoot

Start-Process -FilePath $python `
    -ArgumentList "-m uvicorn backend.app.production:app --host 127.0.0.1 --port 8001 --workers 1" `
    -WorkingDirectory $PSScriptRoot

$ready = $false

for ($i = 0; $i -lt 30; $i++) {
    try {
        $response = Invoke-WebRequest `
            -Uri "http://127.0.0.1:8001/app" `
            -UseBasicParsing -TimeoutSec 2

        if ($response.StatusCode -eq 200) {
            $ready = $true
            break
        }
    }
    catch {
        Start-Sleep -Seconds 1
    }
}

if (-not $ready) {
    throw "Application startup failed. Check the server windows."
}

Start-Process "http://127.0.0.1:8001/app"

Write-Host "BugPilot AI frontend is available." -ForegroundColor Green
