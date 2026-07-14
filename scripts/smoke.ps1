param(
  [string]$WebUrl = "http://localhost:3000",
  [string]$ApiUrl = "http://localhost:8000",
  [string]$ComposeProject = "wanted"
)

$ErrorActionPreference = "Stop"

function Assert-HttpOk {
  param([string]$Url)
  $response = Invoke-WebRequest -Uri $Url -UseBasicParsing -TimeoutSec 10
  if ($response.StatusCode -lt 200 -or $response.StatusCode -ge 300) {
    throw "$Url returned HTTP $($response.StatusCode)"
  }
}

function Assert-ContainerHealthy {
  param([string]$Service)
  $containerId = docker compose -p $ComposeProject ps -q $Service
  if (-not $containerId) {
    throw "No container found for service $Service"
  }
  $status = docker inspect --format '{{if .State.Health}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}' $containerId
  if ($status -ne "healthy" -and $status -ne "running") {
    throw "Service $Service is $status"
  }
}

Assert-HttpOk "$ApiUrl/health"
Assert-HttpOk "$ApiUrl/ready"
Assert-HttpOk "$ApiUrl/api/v1/status"
Assert-HttpOk "$ApiUrl/api/v1/rewards/dashboard"
Assert-HttpOk "$ApiUrl/api/v1/monetization/dashboard"
Assert-HttpOk "$ApiUrl/api/v1/operations/dashboard"
Assert-HttpOk "$ApiUrl/api/v1/production/readiness"
Assert-HttpOk "$ApiUrl/api/v1/expansion/dashboard"
Assert-HttpOk "$WebUrl"
Assert-HttpOk "$WebUrl/robots.txt"
Assert-HttpOk "$WebUrl/sitemap.xml"
Assert-HttpOk "$WebUrl/status"
Assert-HttpOk "$WebUrl/app/rewards"
Assert-HttpOk "$WebUrl/app/monetization"
Assert-HttpOk "$WebUrl/app/operations"
Assert-HttpOk "$WebUrl/app/production"
Assert-HttpOk "$WebUrl/app/expansion"

Assert-ContainerHealthy "postgres"
Assert-ContainerHealthy "redis"
Assert-ContainerHealthy "api"
Assert-ContainerHealthy "worker"
Assert-ContainerHealthy "web"

Write-Host "Smoke checks passed."
