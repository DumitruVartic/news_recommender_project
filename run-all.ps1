<#
Quick setup: Docker containers → Python packages → 5 services in separate windows.
Services: Monolith (8000), Article-Service (8001), Recommendation-Service (8002), Worker, Locust UI (8089).
Visit http://localhost:8089 for load test control panel.
#>

Param()

function Write-Log($msg) { Write-Host "[run-all] $msg" -ForegroundColor Green }
function Write-Err($msg) { Write-Host "[run-all] ERROR: $msg" -ForegroundColor Red }

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $projectRoot

# ============================================================================
# STEP 1: Start Docker containers
# ============================================================================

function Run-Compose($subdir) {
    $path = Join-Path $projectRoot $subdir
    Write-Log "Starting Docker containers in $subdir..."
    Push-Location $path
    docker compose up -d --build
    $ec = $LASTEXITCODE
    Pop-Location
    if ($ec -ne 0) { throw "docker compose failed for $subdir (exit $ec)" }
}

try {
    Write-Log "=========================================="
    Write-Log "Starting full development environment"
    Write-Log "=========================================="

    # Start monolith and EDA stacks
    Run-Compose 'monolith'
    Run-Compose 'event_driven'

    # Wait for all containers to be running
    Write-Log "Waiting for containers to start..."
    $containersToCheck = @(
        'monolith-db-1',
        'event_driven-articles-db-1',
        'event_driven-recommender-db-1',
        'event_driven-redis-1'
    )
    
    $deadline = (Get-Date).AddSeconds(60)
    $allRunning = $false
    while ((Get-Date) -lt $deadline) {
        $allRunning = $true
        foreach ($c in $containersToCheck) {
            $status = docker inspect -f '{{.State.Status}}' $c 2>$null
            if ($status -ne 'running') { $allRunning = $false; break }
        }
        if ($allRunning) { break }
        Start-Sleep -Seconds 2
    }

    if (-not $allRunning) {
        Write-Err "Timeout waiting for containers. Check Docker."
        exit 1
    }

    Write-Log "Containers started!"

    # =========================================================================
    # STEP 2: Sync Python dependencies
    # =========================================================================

    Write-Log "Syncing Python packages with 'uv sync'..."
    uv sync
    if ($LASTEXITCODE -ne 0) {
        Write-Err "uv sync failed"
        exit 1
    }

    # =========================================================================
    # STEP 3: Start services in separate PowerShell windows
    # =========================================================================

    Write-Log "Starting services..."

    $services = @(
        @{
            Name  = "Monolith"
            Cmd   = 'uv run run-monolith'
            Port  = 8000
        },
        @{
            Name  = "Article-Service (EDA)"
            Cmd   = 'uv run run-article-service'
            Port  = 8001
        },
        @{
            Name  = "Recommendation-Service (EDA)"
            Cmd   = 'uv run run-recommendation-service'
            Port  = 8002
        },
        @{
            Name  = "Recommendation Worker (EDA)"
            Cmd   = 'uv run run-recommendation-worker'
            Port  = $null
        },
        @{
            Name  = "Locust Load Test UI (Monolith vs EDA)"
            Cmd   = 'uv run run-locust-comparison'
            Port  = 8089
        }
    )

    # Environment variables for all services
    $envVars = @{
        DEV_RELOAD = '0'
        ARTICLES_DATABASE_URL = 'postgresql://postgres:postgres@localhost:5433/articles'
        RECOMMENDER_DATABASE_URL = 'postgresql://postgres:postgres@localhost:5434/recommender'
        REDIS_HOST = 'localhost'
        REDIS_PORT = '6379'
    }

    foreach ($svc in $services) {
        $portStr = if ($svc.Port) { " (port $($svc.Port))" } else { "" }
        Write-Log "  → $($svc.Name)$portStr"

        # Build env var setup commands properly: "Set-Item Env:KEY value"
        $envSetup = ($envVars.GetEnumerator() | ForEach-Object { "Set-Item Env:$($_.Key) $($_.Value)" }) -join '; '
        $wrapped = "$envSetup; Set-Location -LiteralPath '$projectRoot'; $($svc.Cmd)"
        
        Start-Process pwsh `
            -ArgumentList '-NoExit', '-NoProfile', '-Command', $wrapped `
            -WorkingDirectory $projectRoot
        
        Start-Sleep -Milliseconds 300
    }

    # =========================================================================
    # STEP 4: Done
    # =========================================================================

    Write-Log "=========================================="
    Write-Log "Ready! Services running in separate windows"
    Write-Log "=========================================="
    Write-Log ""
    Write-Log "SERVICE ENDPOINTS:"
    Write-Log "  Monolith:              http://localhost:8000"
    Write-Log "  Article-Service (EDA): http://localhost:8001"
    Write-Log "  Recommendations (EDA): http://localhost:8002"
    Write-Log "  Locust Load Test UI:   http://localhost:8089"
    Write-Log ""
    Write-Log "DATABASES:"
    Write-Log "  Monolith DB:       postgresql://localhost:5432/news (user: postgres)"
    Write-Log "  Articles DB (EDA): postgresql://localhost:5433/articles"
    Write-Log "  Recommender DB (EDA): postgresql://localhost:5434/recommender"
    Write-Log ""
    Write-Log "To run load test:"
    Write-Log "  1. Visit http://localhost:8089"
    Write-Log "  2. Users: 100, Ramp rate: 10, Duration: 5m, leave the host empty"
    Write-Log "  3. Click START to compare Monolith vs EDA"
    Write-Log ""

} catch {
    Write-Err "$($_.Exception.Message)"
    Write-Log "Stack trace: $($_.Exception)"
    exit 1
}
