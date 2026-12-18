# Servidor MCP

El servidor usa el SDK oficial Python **mcp 1.29.0 (rama v1)**, a propósito: es la versión disponible y probada para este proyecto. El libro introduce también el nombre MCPServer del SDK v2. El código de v1 usa FastMCP; no mezcles importaciones entre versiones. La migración a v2 es trabajo futuro independiente, con actualización de clientes y pruebas. Protocolo stdio: el cliente lanza un proceso y usa su entrada/salida estándar; no requiere abrir un puerto MCP.

## 1. Preparar

Arranca el laboratorio con Docker Compose, crea un proyecto y añade sus medios. El contenedor MCP bajo el perfil tools utiliza la misma imagen ya compilada, y recibe solo API_URL y MCP_TOKEN.

```bash
docker compose build mcp
docker compose run --rm -T --no-deps mcp
```

El segundo comando por sí solo espera mensajes MCP: no es una interfaz interactiva de terminal. Para terminar pulsa Ctrl+C. El cliente real debe iniciarlo y comunicarse con él. No añadas `-t` (TTY) ni impresiones de diagnóstico a stdout.

## 2. Conectar un cliente

En el host MCP que admita transporte stdio, configura el equivalente de esta estructura (formato de configuración depende del cliente):

```json
{
 "mcpServers": {
  "pensar-y-crear-lab": {
   "command": "docker",
   "args": ["compose", "--project-directory", "C:/dev/pensar-y-crear-lab", "run", "--rm", "-T", "--no-deps", "mcp"]
  }
 }
}
```

Sustituye la ruta por tu carpeta real. Se incluye archivo de ejemplo `mcp-servers/config.example.json`. En Claude Code o Codex sigue la guía de configuración de servidor MCP de la versión instalada; no copies credenciales manualmente al JSON ni publiques el archivo real. Reinicia el host si requiere recargar configuración. El acceso a Docker puede ser amplio: solo activa el MCP que tú controlas.

## 3. Herramientas

| Tool | Acción | Control |
|---|---|---|
| list_projects | Lista proyectos | Token limitado |
| list_project_media | Lista biblioteca | Pertenencia al proyecto |
| get_media_info | Metadatos de un recurso | ID del proyecto y recurso |
| validate_editing_plan | Comprueba plan | No modifica datos |
| create_editing_plan | Guarda borrador | Nunca aprueba |
| get_editing_plan | Consulta estado/hash | No modifica datos |
| request_export | Encola un plan aprobado | Hash y estado comprobados en API |
| get_render_status | Consulta tarea | Pertenencia al proyecto |
| get_document_studies | Consulta estudios | Solo lectura |

No existe tool de aprobación, borrado de originales, SQL libre, terminal ni rutas arbitrarias. El agente puede pedir exportaciones de un plan previamente aprobado; repetir una petición activa recupera el trabajo pendiente. El token MCP no permite importar ni descargar binarios.

## 4. Prueba guiada con MCP Inspector

Con Node en el host, puedes ejecutar la utilidad oficial MCP Inspector y configurar transporte stdio / comando docker y argumentos anteriores. La instalación y la ejecución del Inspector son opcionales, fuera del entorno Docker base. Lista las herramientas y llama a list_projects. Usa el ID devuelto para consultar list_project_media. Comprueba get_media_info con un ID de otro proyecto; debe informar de error 404 sin revelar recursos. Crea un borrador y prueba request_export antes de aprobar: debe resultar en 409. Aprueba en la web y vuelve a invocar con el hash exacto.

Referencias: https://modelcontextprotocol.io/docs/tools/inspector ; https://github.com/modelcontextprotocol/python-sdk ; https://py.sdk.modelcontextprotocol.io/v2/migration/
