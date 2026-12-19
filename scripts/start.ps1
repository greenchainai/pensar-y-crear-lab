[CmdletBinding()]
param([switch]$SkipModel, [switch]$NoOpen)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)

try {
    Write-Host '[1/4] Preparando configuracion local...'
    & "$PSScriptRoot/setup.ps1"
    # The launcher uses the project .env, not inherited session overrides.
    foreach ($key in @('POSTGRES_PASSWORD','LAB_TOKEN','MCP_TOKEN','OLLAMA_MODEL','OLLAMA_IMAGE','WEB_PORT','API_PORT')) {
        Remove-Item "Env:$key" -ErrorAction SilentlyContinue
    }
    function Read-Setting([string]$key) {
        $pattern = '^\s*' + [regex]::Escape($key) + '\s*=(.*)$'
        $val = ''
        foreach ($line in [System.IO.File]::ReadAllLines((Join-Path (Get-Location) '.env'))) {
            if ($line -cmatch $pattern) { $val = $Matches[1].Trim() }
        }
        return $val.Trim('"').Trim("'")
    }
    docker compose config --quiet
    if ($LASTEXITCODE -ne 0) { throw 'Configuracion Compose invalida.' }

    Write-Host '[2/4] Levantando los servicios. La primera vez puede tardar varios minutos...'
    docker compose up -d --build
    if ($LASTEXITCODE -ne 0) { throw 'No se pudieron iniciar todos los servicios. Revisa docker compose logs --tail=80 api.' }

    Write-Host '[3/4] Preparando el modelo local...'
    $model = Read-Setting 'OLLAMA_MODEL'
    if (!$SkipModel) {
        # Windows PowerShell can turn native stderr into a terminating error
        # while ErrorActionPreference is Stop. A missing model is normal on
        # a first launch. Handle native exit codes explicitly in this phase.
        $savedErrorAction = $ErrorActionPreference
        try {
            $ErrorActionPreference = 'Continue'
            $ready = $false
            $models = @()
            for ($i = 0; $i -lt 24; $i++) {
                $models = @(docker compose exec -T ollama ollama list 2>$null)
                $listExit = $LASTEXITCODE
                if ($listExit -eq 0) { $ready = $true; break }
                Start-Sleep -Seconds 5
            }
            if ($ready) {
                # Listing models succeeds even when the catalog is empty.
                # Compare the first column exactly, not a substring.
                $expectedModel = $model
                $lastPart = ($model -split '/')[-1]
                if ($lastPart -notmatch ':') { $expectedModel = "${model}:latest" }
                $installed = $false
                foreach ($entry in $models) {
                    $columns = ("$entry".Trim() -split '\s+')
                    if ($columns.Count -gt 0 -and $columns[0] -ceq $expectedModel) {
                        $installed = $true
                        break
                    }
                }
                if (!$installed) {
                    Write-Host "Descargando $model (solo es necesario la primera vez)..."
                    # Ollama may write ordinary download progress to stderr.
                    docker compose exec -T ollama ollama pull $model 2>&1 |
                        ForEach-Object { Write-Host ("$_") }
                    $pullExit = $LASTEXITCODE
                    if ($pullExit -ne 0) {
                        Write-Warning 'No se pudo descargar el modelo. Puedes editar video manualmente y volver a ejecutar INICIAR.cmd.'
                    } else { Write-Host 'Modelo local descargado.' }
                } else { Write-Host 'Modelo local ya disponible.' }
            } else {
                Write-Warning 'Ollama no esta listo. La edicion manual sigue disponible; repite el arranque para preparar el modelo.'
            }
        } catch {
            Write-Warning ("No se pudo preparar Ollama: " + $_.Exception.Message + ". La aplicacion seguira en modo manual.")
        } finally {
            $ErrorActionPreference = $savedErrorAction
        }
    } else { Write-Host 'Descarga del modelo omitida.' }

    Write-Host '[4/4] Comprobando la aplicacion...'
    $apiPort = Read-Setting 'API_PORT'
    $webPort = Read-Setting 'WEB_PORT'
    $url = "http://localhost:$webPort"
    $ok = $false
    for ($i = 0; $i -lt 30; $i++) {
        try {
            $health = Invoke-WebRequest -UseBasicParsing -Uri "http://127.0.0.1:$apiPort/health/ready" -TimeoutSec 3
            $web = Invoke-WebRequest -UseBasicParsing -Uri $url -TimeoutSec 3
            if ($health.StatusCode -eq 200 -and $web.StatusCode -eq 200) { $ok = $true; break }
        } catch { Start-Sleep -Seconds 2 }
    }
    if (!$ok) { throw 'Los servicios arrancaron, pero la aplicacion no ha respondido. Revisa docker compose ps y docker compose logs --tail=80 api web.' }
    docker compose ps
    Write-Host ''
    Write-Host "PENSAR Y CREAR LAB listo: $url" -ForegroundColor Green
    Write-Host 'Copia este token de acceso local en la pantalla de inicio (no compartir):'
    Write-Host (Read-Setting 'LAB_TOKEN') -ForegroundColor Cyan
    if (!$NoOpen) {
        try { Start-Process $url } catch { Write-Warning "Abre manualmente $url" }
    }
    exit 0
} catch {
    Write-Host ("ERROR: " + $_.Exception.Message) -ForegroundColor Red
    exit 1
}
