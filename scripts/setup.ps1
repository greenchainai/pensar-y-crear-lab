[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)

function New-Secret {
    $bytes = New-Object byte[] 32
    $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
    try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
    return ([System.BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()
}

$envPath = Join-Path (Get-Location) '.env'
$utf8 = New-Object System.Text.UTF8Encoding($false)
$existing = Test-Path -LiteralPath $envPath
$lines = @()
if ($existing) { $lines = @([System.IO.File]::ReadAllLines($envPath, $utf8)) }

function Get-Value([string]$key) {
    $pattern = '^\s*' + [regex]::Escape($key) + '\s*=(.*)$'
    $value = ''
    foreach ($line in $lines) {
        if ($line -cmatch $pattern) { $value = $Matches[1].Trim() }
    }
    # Standard values from this project, including a surrounding quote pair.
    if ($value.Length -ge 2 -and (($value.StartsWith('"') -and $value.EndsWith('"')) -or
        ($value.StartsWith("'") -and $value.EndsWith("'")))) {
        $value = $value.Substring(1, $value.Length - 2)
    }
    return $value
}

function Set-Value([string]$key, [string]$value) {
    $pattern = '^\s*' + [regex]::Escape($key) + '\s*='
    $script:lines = @($script:lines | Where-Object { $_ -cnotmatch $pattern })
    $script:lines += "$key=$value"
    $script:changed = $true
}

function Test-Token([string]$value) {
    return ($value.Length -ge 24 -and $value -cne 'CHANGE_ME')
}

# Docker must be running to distinguish fresh database storage from an existing database.
if (!(Get-Command docker -ErrorAction SilentlyContinue)) {
    throw 'Instala Docker Desktop y vuelve a ejecutar INICIAR.cmd.'
}
docker info --format '{{.ServerVersion}}' 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Docker no esta iniciado. Abre Docker Desktop y vuelve a intentar.' }
docker compose version --short 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) { throw 'Se requiere Docker Compose v2.' }

$project = $env:COMPOSE_PROJECT_NAME
if (!$project) { $project = Get-Value 'COMPOSE_PROJECT_NAME' }
if (!$project) { $project = 'pensar-crear-lab' }
$volumeNames = @(docker volume ls --format '{{.Name}}')
if ($LASTEXITCODE -ne 0) { throw 'No se pudo comprobar el volumen de PostgreSQL.' }
$dbExists = $volumeNames -contains "${project}_pgdata"
$changed = $false
$password = Get-Value 'POSTGRES_PASSWORD'
if (!$password -or $password -ceq 'CHANGE_ME') {
    if ($dbExists) {
        if (!$password) {
            throw 'Existe un volumen de PostgreSQL pero falta su contrasena en .env. Recupera el .env anterior. No se modificaran tus datos.'
        }
        Write-Warning 'PostgreSQL ya esta inicializado con una contrasena provisional. Se conserva para no perder la conexion. No publiques .env; cambia la contrasena en PostgreSQL y .env de forma coordinada.'
    } else {
        Set-Value 'POSTGRES_PASSWORD' (New-Secret)
    }
}

$lab = Get-Value 'LAB_TOKEN'
if (!(Test-Token $lab)) { $lab = New-Secret; Set-Value 'LAB_TOKEN' $lab }
$mcp = Get-Value 'MCP_TOKEN'
if (!(Test-Token $mcp) -or $mcp -ceq $lab) { Set-Value 'MCP_TOKEN' (New-Secret) }
foreach ($default in @(
    @{ Key='OLLAMA_MODEL'; Value='qwen2.5:3b' },
    @{ Key='OLLAMA_IMAGE'; Value='ollama/ollama:0.40.23' },
    @{ Key='WEB_PORT'; Value='8080' },
    @{ Key='API_PORT'; Value='13000' }
)) {
    if (!(Get-Value $default.Key)) { Set-Value $default.Key $default.Value }
}
foreach ($key in @('WEB_PORT','API_PORT')) {
    $port = 0
    if (![int]::TryParse((Get-Value $key), [ref]$port) -or $port -lt 1 -or $port -gt 65535) {
        throw "$key en .env debe ser un puerto entre 1 y 65535."
    }
}
if ((Get-Value 'WEB_PORT') -eq (Get-Value 'API_PORT')) { throw 'WEB_PORT y API_PORT deben ser distintos.' }
if ($changed) {
    if (!$existing) { $lines = @('# Configuracion local. No subir a GitHub.') + $lines }
    # Write atomically on the same filesystem; no credentials on stdout.
    $tmp = "$envPath.tmp"
    try {
        [System.IO.File]::WriteAllLines($tmp, [string[]]$lines, $utf8)
        if ($existing) { [System.IO.File]::Replace($tmp, $envPath, [NullString]::Value) }
        else { [System.IO.File]::Move($tmp, $envPath) }
    } finally { if (Test-Path -LiteralPath $tmp) { Remove-Item -LiteralPath $tmp -Force } }
    Write-Host 'Configuracion local preparada. Tokens generados o reparados.'
} else {
    Write-Host 'Configuracion local correcta. Se conservan las credenciales existentes.'
}
