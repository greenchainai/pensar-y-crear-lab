#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")/.."
umask 077
command -v docker >/dev/null 2>&1 || { echo 'Instala Docker y Docker Compose v2.' >&2; exit 1; }
docker info --format '{{.ServerVersion}}' >/dev/null 2>&1 || { echo 'Inicia Docker y vuelve a intentar.' >&2; exit 1; }
docker compose version --short >/dev/null 2>&1 || { echo 'Se requiere Docker Compose v2.' >&2; exit 1; }
secret() { od -An -N32 -tx1 /dev/urandom | tr -d ' \n'; }
tmp=$(mktemp .env.tmp.XXXXXX)
trap 'rm -f "$tmp"' EXIT HUP INT TERM
[ ! -f .env ] || cat .env > "$tmp"
get() {
    awk -v key="$1" '{
        if ($0 ~ ("^[[:space:]]*" key "[[:space:]]*=")) {
            sub(/^[^=]*=/, ""); sub(/\r$/, ""); gsub(/^[[:space:]]+|[[:space:]]+$/, ""); value=$0
        }
    } END {print value}' "$tmp" | sed -e 's/^"\(.*\)"$/\1/' -e "s/^'\(.*\)'$/\1/"
}
put() {
    # Preserve all unrelated .env settings/comments; do not evaluate .env as shell.
    awk -v key="$1" -v val="$2" '$0 !~ ("^[[:space:]]*" key "[[:space:]]*=") {print} END {print key "=" val}' "$tmp" > "$tmp.new"
    mv "$tmp.new" "$tmp"
}
project=${COMPOSE_PROJECT_NAME:-$(get COMPOSE_PROJECT_NAME)}
project=${project:-pensar-crear-lab}
volumes=$(docker volume ls --format '{{.Name}}') || { echo 'No se pudo comprobar el volumen de PostgreSQL.' >&2; exit 1; }
password=$(get POSTGRES_PASSWORD)
if [ -z "$password" ] || [ "$password" = CHANGE_ME ]; then
    if printf '%s\n' "$volumes" | grep -Fxq "${project}_pgdata"; then
        [ -n "$password" ] || { echo 'Existe un volumen PostgreSQL: recupera el .env anterior. No se modifican datos.' >&2; exit 1; }
        echo 'AVISO: Se conserva la contrasena provisional de PostgreSQL ya inicializado. Cambiala en PostgreSQL y .env de forma coordinada.' >&2
    else
        put POSTGRES_PASSWORD "$(secret)"
    fi
fi
lab=$(get LAB_TOKEN)
if [ "${#lab}" -lt 24 ] || [ "$lab" = CHANGE_ME ]; then lab=$(secret); put LAB_TOKEN "$lab"; fi
mcp=$(get MCP_TOKEN)
if [ "${#mcp}" -lt 24 ] || [ "$mcp" = CHANGE_ME ] || [ "$mcp" = "$lab" ]; then put MCP_TOKEN "$(secret)"; fi
[ -n "$(get OLLAMA_MODEL)" ] || put OLLAMA_MODEL qwen2.5:3b
[ -n "$(get OLLAMA_IMAGE)" ] || put OLLAMA_IMAGE ollama/ollama:0.40.23
[ -n "$(get WEB_PORT)" ] || put WEB_PORT 8080
[ -n "$(get API_PORT)" ] || put API_PORT 13000
for key in WEB_PORT API_PORT; do
    port=$(get "$key")
    case "$port" in ''|*[!0-9]*) echo "$key debe ser un puerto entre 1 y 65535." >&2; exit 1;; esac
    [ "$port" -ge 1 ] && [ "$port" -le 65535 ] || { echo "$key fuera de rango." >&2; exit 1; }
done
[ "$(get WEB_PORT)" -ne "$(get API_PORT)" ] || { echo 'WEB_PORT y API_PORT deben ser distintos.' >&2; exit 1; }
if [ -f .env ] && cmp -s "$tmp" .env; then
    echo 'Configuracion local correcta. Se conservan las credenciales existentes.'
else
    mv "$tmp" .env
    echo 'Configuracion local preparada. Tokens generados o reparados.'
fi
