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

## Aceptación de la interfaz v1.0.4

1. Crea un proyecto; importa un clip vertical con voz. Comprueba que hay un único archivo en Mis archivos, y un único segmento en la línea de tiempo con su miniatura. Carga su vista previa y reprodúcelo.
2. Genera material de prueba. Deben aparecer cuatro clips de colores y un audio en su sección separada. El montaje original no cambia.
3. Elimina uno de los clips de prueba no referenciados. Confirma la eliminación y comprueba que los archivos propios permanecen. Si intentas eliminar un recurso de un plan guardado, se debe rechazar.
4. Activa Conservar audio y voces originales. Sin música, crea el MP4 y comprueba que conserva el audio. Añade después una pista que cubra el montaje y comprueba la mezcla, ajustando su volumen. Comprueba que un clip sin audio no falla.
5. Pulsa Usar sugerencia del montaje; confirma que refleja los clips seleccionados y que no existe ninguna referencia a cuatro clips fijos. Con Ollama listo, genera una propuesta y revísala. No se aprueba automáticamente.
6. Pulsa Crear vídeo MP4 y cancela la confirmación: no se genera tarea. Repite, confirma y verifica el estado Completado. Pulsa Ver MP4/Reproducir; descarga y comprueba resolución, duración y audio.
7. Actualiza una instalación anterior: confirma que los recursos y planes se conservan; los recursos de origen desconocido se agrupan como Recursos anteriores, sin inferir su procedencia por el nombre.

Pruebas automatizadas: `test_original_audio_and_mix` comprueba dos frecuencias presentes en la mezcla del archivo realmente renderizado, silencio en el segmento sin audio, salida sin audio cuando se desactiva y compatibilidad de un plan anterior. `test_media_origin_thumbnail_and_delete` verifica origen, JPEG real, token y proyecto, eliminación física, protección de referencias y respuesta IA fuera de selección. `test_upgrade_legacy_catalog` aplica las migraciones a SQLite antiguo y comprueba que no se alteran los registros ni se reaplica la migración.

Se ha probado la interfaz en Chromium con FastAPI, SQLite y worker FFmpeg reales en el mismo entorno aislado: importación automática de un MP4, miniatura, sugerencia contextual, generación de prueba separada, eliminación, exportación H.264/AAC y reproducción del MP4 final. Esta prueba no usa Docker ni Ollama.

## Estado de verificación
Consulta STATUS.md para los resultados efectivos. Las pruebas aisladas verifican lógica y contratos, no reemplazan la aceptación de PostgreSQL 17 y Compose. No se dispone de Docker Engine y Ollama en ejecución en el entorno de creación. Se incluye CI para repetir en una máquina con Docker.

## Criterios pendientes
- Arranque Compose completo con PostgreSQL (migraciones y permisos del volumen).
- Smoke con PostgreSQL, reinicio y restauración en un entorno temporal.
- Inferencia real del modelo seleccionado y revisión humana de guion/PDF.
- Uso UI desde navegador, escenarios móviles y distintas resoluciones.
- Pruebas de archivos grandes, códecs diversos y capacidad del equipo.
