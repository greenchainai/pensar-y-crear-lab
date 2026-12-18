#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
if [ -f .env ]; then echo '.env ya existe; no se modifica.'; exit 0; fi
umask 077
secret(){ od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
{
 printf 'POSTGRES_PASSWORD=%s\n' "$(secret)"
 printf 'LAB_TOKEN=%s\n' "$(secret)"
 printf 'MCP_TOKEN=%s\n' "$(secret)"
 printf '%s\n' 'OLLAMA_MODEL=qwen2.5:3b' 'OLLAMA_IMAGE=ollama/ollama:0.40.23' 'WEB_PORT=8080' 'API_PORT=13000'
} > .env
echo '.env generado. Abre .env y usa LAB_TOKEN para acceder.'
