#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
sh scripts/setup.sh
docker compose config --quiet
docker compose up -d --build
if [ "${1:-}" != "--skip-model" ]; then
 model=$(sed -n 's/^OLLAMA_MODEL=//p' .env | head -n 1)
 docker compose exec -T ollama ollama pull "${model:-qwen2.5:3b}" || echo 'Pull fallido: consulta los logs y repite. Edición manual disponible.'
fi
docker compose ps
echo 'Abre http://localhost:8080 (o WEB_PORT en .env).'
