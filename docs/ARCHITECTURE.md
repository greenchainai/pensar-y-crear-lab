# Arquitectura

```mermaid
flowchart LR
  U[Usuario] --> W[React / Nginx]
  W --> A[FastAPI]
  H[Host MCP externo] -->|stdio| M[Servidor MCP]
  M -->|REST token limitado| A
  A --> P[(PostgreSQL)]
  A --> V[(Volumen multimedia)]
  A -->|JSON Schema| O[Ollama]
  R[Worker FFmpeg] --> P
  R --> V
  O --> OM[(Modelos)]
```

## Separación de responsabilidades

- **web**: interacción, formulario, revisiones y descarga; sin acceso directo a datos ni credenciales de DB. El token de usuario solo existe en memoria de la interfaz.
- **api**: aplica permisos, valida las referencias y el esquema, administra archivos y llama a Ollama con catálogo o fragmentos seleccionados.
- **db**: metadatos relacionales; planes JSON canonizados y auditados; cola transaccional. En lugar de Redis se usa PostgreSQL para reducir dependencias.
- **worker**: adquiere una tarea en transacción (`FOR UPDATE SKIP LOCKED` en PostgreSQL), comprueba plan/hash, normaliza segmentos, concatena, normaliza audio a PCM intermedio, conserva voces y mezcla música opcional, recodifica AAC y verifica con ffprobe.
- **mcp**: adaptador stdio del SDK; todas las llamadas pasan por API y token limitado. No monta almacenamiento ni dispone de contraseña DB.
- **ollama**: inferencia local; modelos en volumen propio. No es servidor MCP. El panel IA usa salidas estructuradas; para llamadas de herramientas reales se usa un host MCP externo.
- **migrate**: aplica migraciones idempotentes bajo bloqueo consultivo PostgreSQL; registra versiones.

## Flujo de aprobación

```mermaid
sequenceDiagram
 participant P as Persona
 participant A as API
 participant O as Ollama
 participant D as PostgreSQL
 participant W as Worker
 P->>A: Solicitar propuesta (opcional)
 A->>O: Catálogo + esquema JSON
 O-->>A: Plan propuesto
 A->>A: Validación de negocio
 A->>D: Borrador + hash
 P->>A: Aprobar ID y hash exactos
 A->>D: approved
 P->>A: Exportar plan aprobado
 A->>D: queued
 W->>D: adquirir y procesar
 W->>W: FFmpeg + ffprobe + publicar
 W->>D: succeeded/failed
 P->>A: descargar si succeeded
```

## Modelo de datos

```mermaid
erDiagram
 PROJECTS ||--o{ MEDIA_ASSETS : contiene
 PROJECTS ||--o{ EDIT_PLANS : prepara
 PROJECTS ||--o{ RENDER_JOBS : controla
 EDIT_PLANS ||--o{ RENDER_JOBS : ejecuta
 PROJECTS ||--o{ AUDIT_EVENTS : registra
 PROJECTS ||--o{ DOCUMENT_STUDIES : estudia
 PROJECTS ||--o{ CREATIVE_MANIFESTS : organiza
```

Un plan conserva la lista ordenada de IDs, los intervalos, la pista y el perfil en un JSON con hash SHA-256, sin rutas ni comandos. Los originales referenciados en planes o estudios no se eliminan; los demás pueden retirarse del catálogo mediante una acción explícita del usuario. La biblioteca registra el origen; los medios anteriores a 1.0.4 conservan origen legacy. PostgreSQL conserva las referencias; los binarios se almacenan en el volumen media. Las migraciones SQL están en `database/migrations`.

## Redes
`private` interna: db, migrate, api, worker, ollama y MCP. `webnet`: web y api, publicados solo en 127.0.0.1. `models`: acceso de Ollama a Internet para descargar modelos. No se expone el puerto de DB, el de Ollama ni MCP. Esto no equivale a aislamiento desconectado total del host.
