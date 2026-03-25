$ErrorActionPreference = 'Continue'

Write-Host '== ARGOS QA Check ==' -ForegroundColor Cyan

$checks = @(
  @{ Name = 'health'; Url = 'http://localhost:8000/health' },
  @{ Name = 'docs'; Url = 'http://localhost:8000/docs' },
  @{ Name = 'jobs'; Url = 'http://localhost:8000/api/jobs' },
  @{ Name = 'skills'; Url = 'http://localhost:8000/api/skills' },
  @{ Name = 'system'; Url = 'http://localhost:8000/api/system/status' },
  @{ Name = 'argos publish status'; Url = 'http://localhost:8000/api/v1/argos/publish-status' },
  @{ Name = 'argos social accounts'; Url = 'http://localhost:8000/api/v1/argos/social-accounts' },
  @{ Name = 'argos posts'; Url = 'http://localhost:8000/api/v1/argos/posts' },
  @{ Name = 'argos approval queue'; Url = 'http://localhost:8000/api/v1/argos/approval-queue' },
  @{ Name = 'argos publish queue'; Url = 'http://localhost:8000/api/v1/argos/publish-queue' },
  @{ Name = 'argos analytics'; Url = 'http://localhost:8000/api/v1/argos/analytics' }
)

foreach ($check in $checks) {
  try {
    $resp = Invoke-WebRequest -Uri $check.Url -UseBasicParsing -TimeoutSec 20
    Write-Host ("[OK]   {0} -> {1}" -f $check.Name, $resp.StatusCode) -ForegroundColor Green
  } catch {
    Write-Host ("[FAIL] {0} -> {1}" -f $check.Name, $_.Exception.Message) -ForegroundColor Red
  }
}

Write-Host 'Redis/BullMQ keys:' -ForegroundColor Yellow
docker compose exec redis redis-cli KEYS "bull:instagram-publish:*"

Write-Host 'Worker status:' -ForegroundColor Yellow
docker compose --profile argos-worker ps publish-worker
