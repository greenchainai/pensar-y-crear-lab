# Plan de pruebas y evidencias

## Ejecución local de aceptación (Docker)

```bash
docker compose up -d --build
docker compose exec -T api python examples/smoke.py
docker compose exec -T api python examples/smoke.py --ai
```

El primer smoke comprueba PostgreSQL/API, generación sintética, trabajador FFmpeg y controles de aprobación. El segundo añade una solicitud real a Ollama con el modelo descargado. Es un criterio de aceptación, no una promesa de resultados de inferencia con todos los modelos. Para persistencia, guarda el ID del proyecto, ejecuta docker compose down y up -d, consulta el mismo proyecto y descarga su MP4. Prueba también el cliente MCP de tu elección con los pasos de MCP.md.

## Suite aislada (no requiere modelo)

Dentro de un contenedor separado: `docker compose run --rm --no-deps api python -m unittest discover -s tests -v`. La prueba configura un SQLite temporal y nunca toca la DB de la aplicación. La prueba de MCP usa un API de prueba en localhost y un cliente stdio real. En un entorno Python 3.12 con las dependencias y FFmpeg, desde raíz: `PYTHONPATH=backend:. python -m unittest discover -s tests -v` (en PowerShell: `$env:PYTHONPATH='backend;.'`).

| Caso | Esperado |
|---|---|
| Token incorrecto | 401 |
| MCP crear proyecto o aprobar | 403 |
| Recurso de otro proyecto | 404 |
| Archivo inválido e intervalo fuera de rango | 422 |
| Exportación sin aprobación o hash incorrecto | 409 |
| Repetición durante trabajo activo | Mismo ID de tarea |
| 4 clips de 8 s, pista 32 s | MP4 720×1280, AAC, H.264, duración 32 s ±0,1 |
| Descarga antes de éxito | 409 |
| Modelo simulado: ID inventado | Rechazo de borrador |
| MCP catálogo y llamada real | 9 herramientas; metadatos de la API |
| PDF real y referencia inventada | Extracción de texto y rechazo de referencias inexistentes |
| Path traversal | Rechazo |

## Estado de verificación
Consulta STATUS.md para los resultados efectivos. Las pruebas aisladas verifican lógica y contratos, no reemplazan la aceptación de PostgreSQL 17 y Compose. No se dispone de Docker Engine y Ollama en ejecución en el entorno de creación. Se incluye CI para repetir en una máquina con Docker.

## Criterios pendientes
- Arranque Compose completo con PostgreSQL (migraciones y permisos del volumen).
- Smoke con PostgreSQL, reinicio y restauración en un entorno temporal.
- Inferencia real del modelo seleccionado y revisión humana de guion/PDF.
- Uso UI desde navegador, escenarios móviles y distintas resoluciones.
- Pruebas de archivos grandes, códecs diversos y capacidad del equipo.
