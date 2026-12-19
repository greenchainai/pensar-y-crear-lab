# Inventario API

Prefijo `/api/v1`. Autenticación: encabezado `Authorization: Bearer <token>`. U = usuario LAB_TOKEN; M = MCP_TOKEN. IDs URL-safe y opacos. Respuestas y modelos inspeccionables en Swagger `/docs` o `/openapi.json`.

| Método | Ruta | Identidad | Función |
|---|---|---|---|
| GET | /session | U,M | Identidad y versión |
| GET | /ai/status | U,M | Estado de servidor y modelo |
| GET | /projects | U,M | Listado |
| POST | /projects | U | Crear |
| GET | /projects/{pid} | U,M | Detalle |
| GET | /projects/{pid}/media | U,M | Catálogo |
| POST | /projects/{pid}/media | U | Multipart, campo file |
| POST | /projects/{pid}/demo | U | Generar e importar ejemplo |
| GET | /projects/{pid}/media/{mid} | U,M | Metadatos |
| GET | /projects/{pid}/media/{mid}/file | U | Vista previa/descarga |
| GET | /projects/{pid}/media/{mid}/thumbnail | U | JPEG de fotograma de referencia |
| DELETE | /projects/{pid}/media/{mid} | U | Eliminar recurso sin referencias guardadas |
| POST | /projects/{pid}/plans/validate | U,M | Validar plan JSON |
| POST | /projects/{pid}/plans | U,M | Crear plan borrador |
| GET | /projects/{pid}/plans | U,M | Historial |
| GET | /projects/{pid}/plans/{id} | U,M | Detalle |
| POST | /projects/{pid}/plans/{id}/approve | U | Aprobar hash |
| POST | /projects/{pid}/plans/{id}/export | U,M | Encolar si aprobado |
| POST | /projects/{pid}/ai/plan | U | IA local; crea borrador |
| POST | /projects/{pid}/ai/manifest | U | Guion estructurado |
| GET | /projects/{pid}/manifests | U,M | Manifiestos |
| POST | /projects/{pid}/ai/study | U | Analizar PDFs seleccionados |
| GET | /projects/{pid}/studies | U,M | Estudios existentes |
| GET | /projects/{pid}/jobs | U,M | Tareas |
| GET | /projects/{pid}/jobs/{id} | U,M | Estado |
| GET | /projects/{pid}/jobs/{id}/download | U | MP4 validado |
| GET | /projects/{pid}/audit | U | Últimos 200 eventos |

Salud sin token: GET `/health/live`, GET `/health/ready` (migración y DB, no readiness IA).

## Contratos de muestra
Crear proyecto: `{"name":"Demo","description":"Montaje de 32 segundos"}`. Aprobar/exportar: `{"plan_hash":"hash-devuelto-al-crear-plan"}`. Propuesta IA: `{"prompt":"...","media_ids":["id-video"]}` (media_ids opcional por compatibilidad). Manifiesto: `{"prompt":"..."}`. Estudio: `{"title":"Resumen","objective":"Comparar","media_ids":["id-pdf"]}`.

Errores: 401 token ausente/incorrecto; 403 permiso; 404 recurso o proyecto no encontrado (también recurso de otro proyecto); 409 estado/hash/plan no aprobado/recurso vinculado; 413 tamaño; 415 extensión; 422 formato/validación; 429 cola; 502/503/504 Ollama o tiempo. 500 inesperado sin traza ni secretos en la respuesta.

## Ejemplo PowerShell
```powershell
$token = ((Get-Content .env | Where-Object {$_ -match '^LAB_TOKEN='}) -split '=', 2)[1]
$headers = @{ Authorization = "Bearer $token" }
Invoke-RestMethod http://localhost:13000/api/v1/projects -Headers $headers
```
