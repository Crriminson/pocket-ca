<#
.SYNOPSIS
  Start the demo server: FastAPI backend + ngrok tunnel, then check both.

.DESCRIPTION
  Opens two windows (backend, ngrok) and verifies:
    - the backend answers locally,
    - the public ngrok URL reaches it,
    - Meta's webhook verification would succeed through the tunnel.
  Values come from backend\.env (NGROK_DOMAIN, WHATSAPP_VERIFY_TOKEN).
  Close the two windows to stop. See docs\DEMO_SETUP.md.

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\start-demo.ps1
.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\start-demo.ps1 -CheckOnly
#>
param(
    # Only run the checks; don't start anything.
    [switch]$CheckOnly
)

$ErrorActionPreference = 'Stop'
$Root = Split-Path -Parent $PSScriptRoot
$Backend = Join-Path $Root 'backend'
$Python = Join-Path $Backend 'venv\Scripts\python.exe'
$EnvFile = Join-Path $Backend '.env'
$Port = 8000

function Get-EnvValue([string]$Name) {
    if (-not (Test-Path $EnvFile)) { return '' }
    $line = Get-Content $EnvFile | Where-Object { $_ -match "^$Name=" } | Select-Object -First 1
    if ($line) { return ($line -split '=', 2)[1].Trim() }
    return ''
}

function Write-Check([bool]$Ok, [string]$Text) {
    if ($Ok) { Write-Host "  [OK]   $Text" -ForegroundColor Green }
    else { Write-Host "  [FAIL] $Text" -ForegroundColor Red }
}

function Test-Url([string]$Url, [string]$Expect) {
    # $Expect: exact body expected; empty means "the backend's health JSON".
    # The ngrok header skips ngrok's browser warning page, which would
    # otherwise answer 200 without ever reaching the backend.
    try {
        $r = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 8 `
            -Headers @{ 'ngrok-skip-browser-warning' = '1' }
        if ($Expect) { return ($r.Content.Trim() -eq $Expect) }
        return ($r.Content -match '"service"\s*:\s*"pocket-ca-backend"')
    } catch { return $false }
}

function Wait-Url([string]$Url, [string]$Expect, [int]$Seconds) {
    for ($i = 0; $i -lt $Seconds; $i++) {
        if (Test-Url $Url $Expect) { return $true }
        Start-Sleep -Seconds 1
    }
    return $false
}

# --- Preconditions --------------------------------------------------------
$Domain = Get-EnvValue 'NGROK_DOMAIN'
$VerifyToken = Get-EnvValue 'WHATSAPP_VERIFY_TOKEN'
$Ngrok = (Get-Command ngrok -ErrorAction SilentlyContinue).Source
if (-not $Ngrok) {
    # winget installs here; a shell opened before the install has no PATH entry yet.
    $Ngrok = @(
        (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Links\ngrok.exe')
        (Get-ChildItem (Join-Path $env:LOCALAPPDATA 'Microsoft\WinGet\Packages') -Recurse -Filter ngrok.exe -ErrorAction SilentlyContinue |
            Select-Object -First 1 -ExpandProperty FullName)
    ) | Where-Object { $_ -and (Test-Path $_) } | Select-Object -First 1
}

$problems = @()
if (-not (Test-Path $Python)) { $problems += "No backend venv at $Python (see README: Running locally)." }
if (-not (Test-Path $EnvFile)) { $problems += 'No backend\.env (copy backend\.env.example).' }
if (-not $Domain) { $problems += 'NGROK_DOMAIN is empty in backend\.env.' }
if (-not $Ngrok) { $problems += 'ngrok not found. Install: winget install Ngrok.Ngrok' }
if ($problems) {
    $problems | ForEach-Object { Write-Host "  [FAIL] $_" -ForegroundColor Red }
    exit 1
}

$Local = "http://127.0.0.1:$Port"
$Public = "https://$Domain"

# --- Start ----------------------------------------------------------------
if (-not $CheckOnly) {
    if (Test-Url "$Local/api/health" '') {
        Write-Host "Backend already running on port $Port, reusing it."
    } else {
        Write-Host 'Starting backend...'
        Start-Process powershell -WorkingDirectory $Backend -ArgumentList @(
            '-NoExit', '-Command',
            "`$Host.UI.RawUI.WindowTitle = 'pocket-ca backend'; & '$Python' -m uvicorn main:app --host 127.0.0.1 --port $Port"
        )
    }

    if (Get-Process ngrok -ErrorAction SilentlyContinue) {
        Write-Host 'ngrok already running, reusing it.'
    } else {
        Write-Host "Starting ngrok on $Domain..."
        Start-Process powershell -ArgumentList @(
            '-NoExit', '-Command',
            "`$Host.UI.RawUI.WindowTitle = 'pocket-ca ngrok'; & '$Ngrok' http --url=$Domain $Port"
        )
    }
}

# --- Checks ---------------------------------------------------------------
Write-Host ''
Write-Host 'Checking...'
$okLocal = Wait-Url "$Local/api/health" '' 40
Write-Check $okLocal "Backend answers locally ($Local)"

$okPublic = $okLocal -and (Wait-Url "$Public/api/health" '' 30)
Write-Check $okPublic "Public URL reaches the backend ($Public)"

if ($VerifyToken) {
    $challenge = 'demo-check'
    $verifyUrl = "$Public/api/v1/webhooks/whatsapp?hub.mode=subscribe&hub.verify_token=$VerifyToken&hub.challenge=$challenge"
    $okHook = $okPublic -and (Test-Url $verifyUrl $challenge)
    Write-Check $okHook 'WhatsApp webhook verification works through the tunnel'
} else {
    Write-Host '  [SKIP] WHATSAPP_VERIFY_TOKEN not set, WhatsApp check skipped' -ForegroundColor Yellow
}

Write-Host ''
if ($okLocal -and $okPublic) {
    Write-Host "Demo server is up: $Public" -ForegroundColor Green
    Write-Host 'Keep this laptop awake, online and plugged in. Close the two windows to stop.'
} else {
    Write-Host 'Something is not up. See the Troubleshooting section of docs\DEMO_SETUP.md.' -ForegroundColor Red
    exit 1
}
