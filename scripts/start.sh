#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
skip=false
open=true
for arg in "$@"; do
    case "$arg" in --skip-model) skip=true;; --no-open) open=false;; *) echo "Opcion desconocida: $arg" >&2; exit 1;; esac
done
echo '[1/4] Preparando configuracion local...'
sh scripts/setup.sh
unset POSTGRES_PASSWORD LAB_TOKEN MCP_TOKEN OLLAMA_MODEL OLLAMA_IMAGE WEB_PORT API_PORT
get() {
    awk -v key="$1" '{
        if ($0 ~ ("^[[:space:]]*" key "[[:space:]]*=")) {
            sub(/^[^=]*=/, ""); sub(/\r$/, ""); gsub(/^[[:space:]]+|[[:space:]]+$/, ""); value=$0
        }
    } END {print value}' .env | sed -e 's/^"\(.*\)"$/\1/' -e "s/^'\(.*\)'$/\1/"
}
docker compose config --quiet
echo '[2/4] Levantando servicios. La primera vez puede tardar varios minutos...'
docker compose up -d --build
echo '[3/4] Preparando modelo local...'
if [ "$skip" = false ]; then
    model=$(get OLLAMA_MODEL)
    i=0
    while ! docker compose exec -T ollama ollama list >/dev/null 2>&1 && [ "$i" -lt 24 ]; do i=$((i+1)); sleep 5; done
    if docker compose exec -T ollama ollama list >/dev/null 2>&1; then
        docker compose exec -T ollama ollama show "$model" >/dev/null 2>&1 ||
            docker compose exec -T ollama ollama pull "$model" ||
            echo 'Modelo no disponible. La edicion manual sigue disponible; repite el arranque.'
    else echo 'Ollama no esta listo. La edicion manual sigue disponible.'; fi
fi
echo '[4/4] Comprobando API y mostrando acceso...'
docker compose exec -T api python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health/ready',timeout=5)"
docker compose ps
url="http://localhost:$(get WEB_PORT)"
printf '\nPENSAR Y CREAR LAB: %s\nToken de acceso local (no compartir):\n%s\n' "$url" "$(get LAB_TOKEN)"
if [ "$open" = true ]; then
    if command -v xdg-open >/dev/null 2>&1; then xdg-open "$url" >/dev/null 2>&1 || true
    elif command -v open >/dev/null 2>&1; then open "$url" >/dev/null 2>&1 || true
    fi
fi
