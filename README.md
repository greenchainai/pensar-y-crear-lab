# PENSAR Y CREAR LAB

**De los prompts a los agentes inteligentes** · Versión 1.0.0 candidata a validación local

Proyecto didáctico que acompaña el libro *Pensar y crear con IA*. Construye un montaje real de vídeo y utiliza IA local para proponer planes verificables. Incluye guiones y un estudio de PDF como extensiones separadas. Está pensado para una persona y un ordenador, no para exposición pública o producción multiusuario.

## Inicio rápido — Docker es obligatorio para el entorno de referencia

Requisitos: Docker Desktop (Windows/macOS, con Compose v2) o Docker Engine + Compose v2 (Linux); conexión inicial para descargar imágenes, dependencias y modelo. Como punto de partida orientativo, 8 GB de RAM disponibles para Docker y 15–25 GB libres; 16 GB de RAM total o más facilita el trabajo con IA. El rendimiento varía; la edición manual no necesita un modelo. No se requiere Python, Node o PostgreSQL instalados en el host.

### Windows (PowerShell)

Descomprime el ZIP en una carpeta local corta; abre PowerShell allí, con Docker Desktop iniciado:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\setup.ps1
docker compose up -d --build
docker compose ps
docker compose exec -T ollama ollama pull qwen2.5:3b
```

El cambio de política se limita a ese proceso de PowerShell; el script solo genera secretos locales. Alternativa: `powershell -NoProfile -ExecutionPolicy Bypass -File .\scripts\start.ps1` realiza todos los pasos. Usa `-SkipModel` para empezar sin descargar el modelo.

### Linux/macOS

```bash
sh scripts/setup.sh
docker compose up -d --build
docker compose ps
docker compose exec -T ollama ollama pull qwen2.5:3b
```

También `sh scripts/start.sh` (o `--skip-model`). El script de configuración no sobreescribe un `.env` previo.

### Utilización

1. Abre **http://localhost:8080**. Si cambiaste `WEB_PORT`, usa ese puerto.
2. En la pantalla de acceso introduce **LAB_TOKEN** de tu archivo `.env` (no confundas con MCP_TOKEN). No compartas los tokens.
3. Crea un proyecto, pulsa **Ejemplo** para generar recursos sintéticos o importa clips y música.
4. Si el ejemplo ya prepara los cuatro clips, verifica orden, recortes y salida. Pulsa **Validar**, **Guardar borrador**, **Aprobar plan**, **Exportar MP4**. Consulta Exportaciones y descarga el resultado.
5. Con Ollama listado como listo, solicita «Une los cuatro clips en orden, incorpora la música de fondo y prepara un vídeo vertical de 32 segundos». Revisa el borrador y compáralo con el montaje manual. Un modelo pequeño puede equivocarse; si la salida no cumple el contrato se rechaza.
6. Opcional: prueba **Guion IA** y **Estudio documental** (PDF con texto extraíble, máximo 5 documentos por estudio).

API: http://localhost:13000/docs · Health: http://localhost:13000/health/ready. Swagger ofrece Authorize: introduce LAB_TOKEN; las pruebas automatizadas no requieren Swagger.

## Qué contiene el proyecto

| Servicio | Responsabilidad |
|---|---|
| web | React/Vite compilado, Nginx, proxy a API |
| api | FastAPI, autenticación local, validación, catálogo, planes inmutables, Ollama |
| db | PostgreSQL persistente; no publicado en el host |
| migrate | Migraciones SQL al arrancar (servicio de una sola ejecución) |
| worker | FFmpeg/ffprobe, cola durable, progreso y resultado comprobado |
| ollama | Modelo local configurable, volumen independiente |
| mcp | Proceso stdio bajo demanda, SDK MCP con identidad de permisos limitados |

El servidor MCP se inicia desde un host compatible, no como web pública. Véase [Integración MCP](docs/MCP.md). El modelo propone un plan JSON y el backend lo interpreta; no hay llamadas automáticas del modelo a comandos ni a MCP en el panel IA. Un cliente MCP externo sí descubre e invoca las herramientas reales.

## Documentación principal

- [PROJECT](docs/PROJECT.md): visión, entregas y alcance.
- [SPECIFICATIONS](docs/SPECIFICATIONS.md): requisitos, criterios de aceptación.
- [ARCHITECTURE](docs/ARCHITECTURE.md): componentes, redes, flujo de datos y modelo.
- [API_INVENTORY](docs/API_INVENTORY.md): rutas y permisos.
- [MCP](docs/MCP.md): servidor, configuración de clientes, Inspector.
- [OLLAMA](docs/OLLAMA.md): modelo, esquema de respuesta y límites.
- [SECURITY](docs/SECURITY.md), [OPERATIONS](docs/OPERATIONS.md): seguridad, arranque, diagnóstico, backup.
- [TESTING](docs/TESTING.md), [STATUS](docs/STATUS.md), [RELEASES](docs/RELEASES.md), [DECISIONS](docs/DECISIONS.md).
- [AGENTS.md](AGENTS.md), [CLAUDE.md](CLAUDE.md): reglas compartidas para agentes de desarrollo.
- [Labs](labs/README.md), [prompts](prompts/README.md), [skills](skills/README.md), [agents](agents/README.md).

## Comprobación y parada

```bash
docker compose exec -T api python examples/smoke.py
docker compose exec -T api python examples/smoke.py --ai  # modelo descargado
docker compose logs -f api worker
docker compose down
```

Los volúmenes sobreviven a `down`. **No uses down -v** para resolver incidencias: eliminaría base, archivos y modelos. No se necesita Git para ejecutar, pero el código está organizado para un futuro repositorio.

## Estado de verificación

Se han ejecutado pruebas de API, autorización, almacenamiento, generación multimedia real y servidor MCP en entornos aislados con SQLite y con PostgreSQL 16.2 real. El frontend se ha compilado con npm. Aquí no se dispone de Docker Engine ni Ollama en ejecución: el arranque integrado con PostgreSQL 17 de Compose, la descarga del modelo y la inferencia real quedan pendientes de la prueba de aceptación en el equipo del lector. No se afirma que exista un despliegue de producción. Consulta [TESTING](docs/TESTING.md) para el detalle.

No incluyas material audiovisual o PDF sin autorización. Consulta [LICENSE.md](LICENSE.md) antes de publicar o redistribuir el código.
