param(
    [switch]$NoNewWindows
)

$ErrorActionPreference = "Stop"

$root = Split-Path -Parent $PSScriptRoot
$backend = Join-Path $root "backend"
$frontend = Join-Path $root "frontend"
$backendEnv = Join-Path $backend ".env"
$runningOnWindows = $env:OS -eq "Windows_NT"

function Get-PoetryCommand {
    $poetry = Get-Command poetry -ErrorAction SilentlyContinue
    if ($poetry) {
        return $poetry.Source
    }

    $fallback = Join-Path $HOME "AppData\Roaming\Python\Python312\Scripts\poetry.exe"
    if (Test-Path $fallback) {
        return $fallback
    }

    throw "Poetry was not found. Install Poetry first, then run this command again."
}

function Ensure-BackendEnv {
    if (Test-Path $backendEnv) {
        return
    }

    @"
ENVIRONMENT=local
DOMAIN=localhost
HOST=0.0.0.0
PORT=8000
API_V1_STR=/api/v1
SECRET_KEY=local-secret-key-change-me
BACKEND_CORS_ORIGINS=http://localhost:3000
POSTGRES_SERVER=localhost
POSTGRES_PORT=5432
POSTGRES_USER=toolbox
POSTGRES_PASSWORD=toolbox
POSTGRES_DB=toolbox
REDIS_HOST=localhost
REDIS_PORT=6379
QUEUE_REDIS_BROKER_URL=redis://localhost:6379
QUEUE_REDIS_RESULT_BACKEND=redis://localhost:6379
SMTP_TLS=false
SMTP_SSL=false
SMTP_PORT=1025
SMTP_HOST=localhost
SMTP_USER=
SMTP_PASSWORD=
EMAIL_SENDER_ADDRESS=no-reply@localhost
EMAIL_SENDER_NAME=Toolbox
LOG_LEVEL=INFO
LOG_HANDLERS=stream
JWT_SECRET_KEY=local-jwt-secret-change-me
JWT_ALGORITHM=HS256
FIRST_USER_EMAIL=admin@example.com
FIRST_USER_PASSWORD=admin123
USER_REGISTRATION_ALLOWED=true
"@ | Set-Content -Path $backendEnv -Encoding UTF8
}

function Is-PortOpen([int]$Port) {
    try {
        $client = [System.Net.Sockets.TcpClient]::new()
        $asyncResult = $client.BeginConnect("127.0.0.1", $Port, $null, $null)
        $connected = $asyncResult.AsyncWaitHandle.WaitOne(500)
        if ($connected -and $client.Connected) {
            $client.Close()
            return $true
        }
        $client.Close()
        return $false
    }
    catch {
        return $false
    }
}

$poetry = Get-PoetryCommand
Ensure-BackendEnv

Write-Host "Starting backend dependency containers..."
Push-Location $backend

$dockerInfo = & docker info 2>$null
if (-not $?) {
    throw "Docker engine is not running. Start Docker Desktop and run this command again."
}

$services = @("db", "redis", "mailhog")
if (Is-PortOpen 6379) {
    $services = @("db", "mailhog")
    Write-Host "Port 6379 is already in use. Skipping docker redis service and using existing Redis."
}

& docker compose up -d @services

Write-Host "Installing backend dependencies (poetry install --no-root)..."
& $poetry -C $backend install --no-root

Write-Host "Running backend migrations..."
& $poetry -C $backend run alembic upgrade head

Write-Host "Seeding initial backend data..."
if ($runningOnWindows) {
    & $poetry -C $backend run python -c "import asyncio; asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy()); from toolbox.initial_data import main; asyncio.run(main())"
}
else {
    & $poetry -C $backend run python -m toolbox.initial_data
}

if ($LASTEXITCODE -ne 0) {
    Write-Warning "Initial data seeding failed. Continuing startup without seed data."
}

Pop-Location

if (-not (Test-Path (Join-Path $frontend "node_modules"))) {
    Write-Host "Installing frontend dependencies..."
    & npm --prefix $frontend install
}

$backendCmd = "Set-Location '$backend'; `$env:PYTHONPATH=(Get-Location).Path; & '$poetry' run uvicorn toolbox.main:app --reload --host 0.0.0.0 --port 8000"
$frontendCmd = "npm --prefix '$frontend' run dev"

if ($NoNewWindows) {
    Write-Host "Starting backend in current window..."
    Start-Job -Name "toolbox-backend" -ScriptBlock {
        param($cmd)
        powershell -NoProfile -Command $cmd
    } -ArgumentList $backendCmd | Out-Null

    Write-Host "Starting frontend in current window..."
    Start-Job -Name "toolbox-frontend" -ScriptBlock {
        param($cmd)
        powershell -NoProfile -Command $cmd
    } -ArgumentList $frontendCmd | Out-Null

    Write-Host "Background jobs started: toolbox-backend, toolbox-frontend"
}
else {
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $backendCmd
    Start-Process powershell -ArgumentList "-NoExit", "-Command", $frontendCmd
    Write-Host "Launched backend and frontend in separate PowerShell windows."
}

Write-Host "Frontend: http://localhost:3000"
Write-Host "Backend:  http://localhost:8000"
Write-Host "API docs: http://localhost:8000/docs"
