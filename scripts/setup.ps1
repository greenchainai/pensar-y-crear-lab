[CmdletBinding()]
param()
$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (Test-Path .env) { Write-Host '.env ya existe; no se modificará.'; return }
function New-Secret {
  $bytes = New-Object byte[] 32
  $rng = [System.Security.Cryptography.RandomNumberGenerator]::Create()
  try { $rng.GetBytes($bytes) } finally { $rng.Dispose() }
  return ([System.BitConverter]::ToString($bytes)).Replace('-', '').ToLowerInvariant()
}
$lines = @(
 "POSTGRES_PASSWORD=$(New-Secret)",
 "LAB_TOKEN=$(New-Secret)",
 "MCP_TOKEN=$(New-Secret)",
 'OLLAMA_MODEL=qwen2.5:3b',
 'OLLAMA_IMAGE=ollama/ollama:0.40.23',
 'WEB_PORT=8080',
 'API_PORT=13000'
)
[System.IO.File]::WriteAllLines((Join-Path (Get-Location) '.env'), $lines, (New-Object System.Text.UTF8Encoding($false)))
Write-Host '.env creado. Copia el valor LAB_TOKEN al iniciar sesion. No compartas el archivo.'
