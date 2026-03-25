param(
  [switch]$WithWorker,
  [switch]$WithDebug,
  [switch]$WithCockpit
)

$ErrorActionPreference = 'Stop'

Write-Host '== ARGOS Bootstrap ==' -ForegroundColor Cyan

$profiles = @()
if ($WithWorker) { $profiles += '--profile argos-worker' }
if ($WithDebug) { $profiles += '--profile debug' }

$profileArgs = ($profiles -join ' ')

Write-Host 'Subindo backend/core services...' -ForegroundColor Yellow
if ($profileArgs) {
  Invoke-Expression "docker compose $profileArgs up -d"
} else {
  docker compose up -d
}

Write-Host 'Validando backend...' -ForegroundColor Yellow
try {
  $health = Invoke-RestMethod 'http://localhost:8000/health'
  Write-Host "Backend OK: $($health.status)" -ForegroundColor Green
} catch {
  Write-Host 'Backend nao respondeu em /health' -ForegroundColor Red
}

if ($WithCockpit) {
  Write-Host 'Para subir o cockpit em outro terminal:' -ForegroundColor Yellow
  Write-Host 'cd C:\Users\lucas\publisher-os-cockpit' -ForegroundColor Gray
  Write-Host 'npm run dev -- --port 3002' -ForegroundColor Gray
}

Write-Host 'Bootstrap concluido.' -ForegroundColor Green
