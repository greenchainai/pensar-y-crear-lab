# Operación, diagnóstico y recuperación

## Comandos
```bash
docker compose config --quiet
docker compose up -d --build
docker compose ps -a
docker compose logs migrate
docker compose logs api worker
docker compose logs ollama
docker compose down
```

`migrate` en estado Exited (0) es normal. El servidor MCP no permanece arrancado si no existe un host que dialogue con él. Espera al estado healthy de la API. Puertos: WEB_PORT por defecto 8080, API_PORT 13000. Si están ocupados cambia .env y recrea servicios.

| Síntoma | Diagnóstico |
|---|---|
| No abre la web | Docker activo, compose ps, puerto, logs web |
| API 503 ready | logs db/migrate/api; confirmar esquema y conexión |
| Error 401 | LAB_TOKEN, no MCP_TOKEN; cerrar sesión y reintroducir |
| Error 422 | Revisar intervalo, tipo y audio; comprobar descarga del modelo o salida JSON |
| IA no lista | ollama list; pull; modelo de .env debe coincidir; up -d api |
| Render fallido | logs worker y estado; recurso incompatible o tiempo/espacio |
| Tarea en running tras parada | Al arrancar el único worker, recover la marca failed; solicita nueva |
| MCP no aparece | Revisar ruta al proyecto, Docker activo, imagen construida, stdio sin TTY |

## Persistencia y copia de seguridad — sin borrar volúmenes

Los volúmenes de Docker son pgdata, media y modeldata. El modelo se puede volver a descargar; la base de datos y el volumen media forman una unidad de recuperación. Para una copia coordinada, detén API, web y worker (y cierra clientes MCP); mantén db ejecutándose. No hagas cambios durante la copia.

Utiliza un archivo dump generado dentro del contenedor, no redirección binaria desde Windows PowerShell. Crea `backups` local, y copia el dump y el volumen multimedia mediante herramientas Docker.
```bash
docker compose stop web api worker
docker compose exec -T db pg_dump -U lab -d lab -Fc -f /tmp/lab.dump
docker compose cp db:/tmp/lab.dump backups/lab.dump
docker compose run --rm --no-deps --user 0 worker sh -c 'tar -czf /tmp/media.tgz -C /data media exports && cp /tmp/media.tgz /data/tmp/backup-media.tgz'
docker compose cp worker:/data/tmp/backup-media.tgz backups/media.tgz
docker compose run --rm --no-deps --user 0 worker rm -f /data/tmp/backup-media.tgz
docker compose up -d api worker web
```

Crea primero la carpeta backups. Protege ambos ficheros como información privada. Conserva .env por separado, de forma segura, y documenta la versión del código. No borres el backup al finalizar. Para recuperar, crea un entorno de prueba aislado con otro nombre de proyecto Compose (por ejemplo `docker compose -p lab-restore ...`), otros puertos y volúmenes nuevos. Restaura con pg_restore sobre la DB de prueba vacía y extrae media.tgz en /data conservando permisos uid 10001. Comprueba proyectos, originales y descarga. No se incluye un script destructivo automático; ensaya el procedimiento antes de cualquier intervención real. Si cambias la contraseña de Postgres en .env tras inicializar, debes cambiarla también en DB; no borres volúmenes para solucionar un desajuste.

## Salud y observabilidad
GET /health/live y /health/ready. Consulta estado de modelo separado. Audit registra actor, evento, fecha, objeto y detalle de negocio; el worker añade tiempo de render y características resultantes. Logs del contenedor ayudan a diagnosticar arranque y fallos. Esta versión no incorpora Prometheus/Grafana ni monitor histórico.

## Incidencias de datos
No edites manualmente los identificadores o archivos almacenados. Las exportaciones se publican atómicamente tras validarse; si una parada ocurre entre publicar y confirmar la DB, puede quedar un archivo huérfano sin descarga accesible. Recuperación del worker es conservadora: no reejecuta automáticamente. Los temporales de un SIGKILL pueden requerir limpieza manual con el trabajador parado.
