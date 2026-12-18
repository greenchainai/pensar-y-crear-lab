[CmdletBinding()]
param([switch]$SkipModel)
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
& "$PSScriptRoot/setup.ps1"
if (!(Test-Path .env)) { throw 'No se ha creado .env' }
docker compose config --quiet
if ($LASTEXITCODE -ne 0) { throw 'Configuracion Compose invalida' }
docker compose up -d --build
if ($LASTEXITCODE -ne 0) { throw 'Error levantando servicios; ejecuta docker compose logs' }
if (!$SkipModel) {
 $model = ((Get-Content .env | Where-Object { $_ -match '^OLLAMA_MODEL=' } | Select-Object -First 1) -split '=', 2)[1]
 if (!$model) { $model='qwen2.5:3b' }
 docker compose exec -T ollama ollama pull $model
 if ($LASTEXITCODE -ne 0) { Write-Warning 'Modelo no disponible. Repite el pull; la edicion manual sigue disponible.' }
}
docker compose ps
Write-Host 'Interfaz: http://localhost:8080 (o el WEB_PORT de .env); token LAB_TOKEN de .env'
