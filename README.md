# PENSAR Y CREAR LAB

**De los prompts a los agentes inteligentes** · Versión 1.0.4 candidata a validación local



**Cómpralo el libro en Amazon y apóyame para seguir investigando:** https://amzn.eu/d/02CA3hi9

Proyecto didáctico que acompaña el libro *Pensar y crear con IA*. Construye un montaje real de vídeo y utiliza IA local para proponer planes verificables. Incluye guiones y un estudio de PDF como extensiones separadas. El código se distribuye desde GitHub, pero la aplicación se ejecuta en tu ordenador: no es un servicio web público ni un entorno de producción multiusuario.

## Obtener el proyecto desde GitHub

El repositorio del laboratorio acompaña al libro *Pensar y crear con IA*. En él encontrarás el código fuente, la documentación técnica, los ejemplos, los ejercicios y el historial de cambios.

**Repositorio:** [greenchainai/pensar-y-crear-lab](https://github.com/greenchainai/pensar-y-crear-lab).

### Clonar el repositorio (recomendado)

Instala [Git](https://git-scm.com/) si aún no lo tienes. Abre una terminal en la carpeta donde quieras guardar el proyecto y ejecuta:

```bash
git clone https://github.com/greenchainai/pensar-y-crear-lab.git
cd pensar-y-crear-lab
```

Esta opción permite estudiar el código, desarrollar nuevas funciones y obtener las actualizaciones mediante Git.

### Alternativa: descargar desde GitHub

Si no quieres utilizar Git, abre la página del repositorio y selecciona **Code → Download ZIP**. Descomprime el código en una carpeta local y abre la raíz del proyecto, donde se encuentra `compose.yaml`. No es necesario instalar Git para ejecutar el proyecto desde el código descargado.

## Inicio rápido — ejecutar el laboratorio

**Requisito:** Docker Desktop iniciado (Windows/macOS) o Docker Engine con Compose v2 (Linux). La primera ejecución necesita conexión a Internet para descargar imágenes, dependencias y el modelo. Como referencia, reserva 8 GB de RAM para Docker y 15–25 GB de disco libre. No necesitas instalar Python, Node.js, PostgreSQL, FFmpeg u Ollama en el host, ni crear un entorno virtual o un archivo `.env` manualmente.

### Iniciar en Windows

En la carpeta raíz del proyecto, haz doble clic en **INICIAR.cmd**. También puedes ejecutarlo desde PowerShell:

```powershell
.\INICIAR.cmd
```

El asistente prepara la configuración y las credenciales locales, levanta Docker Compose, descarga el modelo si falta y abre la aplicación. La primera vez puede tardar varios minutos. La ventana muestra el token de acceso local: cópialo en la pantalla de inicio. No lo compartas.

Para detener la aplicación, haz doble clic en **DETENER.cmd**. Los datos se conservan.

### Iniciar en Linux/macOS

Desde la raíz del proyecto:

```bash
sh iniciar.sh
```

Para detener la aplicación: `docker compose down`.

### Opciones avanzadas

- Windows: `INICIAR.cmd -SkipModel` inicia sin descargar el modelo; añade `-NoOpen` si no quieres abrir el navegador.
- Linux/macOS: `sh iniciar.sh --skip-model --no-open`.
- El modelo se descarga en su volumen de Docker y se reutiliza en arranques posteriores.
- El instalador conserva las credenciales válidas de instalaciones existentes. No edites `.env.example` ni lo copies manualmente a `.env`.
- Si ya existe un volumen de PostgreSQL, se conserva su contraseña configurada para no interrumpir el acceso. Si falta el `.env` de una instalación existente, recupera el archivo original antes de continuar.

### Utilización — crea y reproduce tu primer vídeo

1. Abre **http://localhost:8080** (o el puerto configurado en `WEB_PORT`).
2. Introduce el **LAB_TOKEN** mostrado por el asistente de inicio. No compartas el token.
3. Crea un proyecto y pulsa **Importar archivos**. Si importas un vídeo de ocho segundos, solo se registra ese archivo y se añade al montaje. La opción de incorporación automática está activada; puedes desactivarla e incorporar clips con **+**. No se fragmentan vídeos automáticamente.
4. En **Biblioteca**, los recursos propios aparecen en **Mis archivos**, mientras que los sintéticos aparecen en **Material de prueba**. Si actualizas desde una versión anterior, los recursos de origen desconocido se conservan en **Recursos anteriores**.
5. En la línea de tiempo, comprueba las miniaturas reales, el orden, la duración y los recortes. Selecciona la casilla **Conservar audio y voces originales** (activada para un montaje nuevo). La música es opcional: añade una pista que cubra todo el montaje y ajusta su volumen. Los clips silenciosos aportan silencio.
6. Pulsa **Crear vídeo MP4** y confirma los parámetros. Se valida, guarda, aprueba y encola el plan con tu autorización.
7. En **Exportaciones**, cuando la tarea figure **Completado**, pulsa **Ver MP4** y **Reproducir**, o descarga el archivo. Si hay un error, revisa su mensaje en esa pestaña.

**Material de prueba (opcional).** Generar material de prueba crea cuatro clips sintéticos de 8 segundos y una pista de 32 segundos. No altera el montaje ni transforma los vídeos importados. Para probarlos, añade los cuatro clips con **+**, selecciona la pista y exporta. Puedes limpiar el montaje sin perder recursos.

**Uso de IA.** Con Ollama listo, añade al montaje solo los clips y audio que deseas utilizar. Pulsa **Usar sugerencia del montaje**, adapta la instrucción y solicita **Generar propuesta IA**. Ollama recibe los metadatos de los recursos seleccionados, no el contenido audiovisual. La API rechaza IDs fuera de la selección. Revisa la propuesta y pulsa **Crear vídeo MP4**; Ollama propone, FFmpeg genera. La IA no crea escenas nuevas. Los botones **Validar**, **Guardar borrador**, **Aprobar plan** y **Exportar MP4** siguen disponibles para estudiar el proceso por separado.

**Eliminar recursos.** Utiliza el botón × de la biblioteca y confirma; retira el archivo de la biblioteca y elimina su copia local si no pertenece a un plan o estudio guardado. Los recursos vinculados quedan protegidos para preservar el historial y las exportaciones reproducibles. El archivo original de tu equipo (fuera de Docker) no se modifica. Los planes guardados con versiones anteriores mantienen su comportamiento de audio; para conservar las voces, abre el plan, activa la casilla y aprueba un nuevo borrador.

**Límites:** la vista previa reproduce un clip individual; el montaje completo requiere un render. Las miniaturas muestran un fotograma de referencia del archivo; la línea de tiempo indica los intervalos acumulados y permite reordenar con flechas y recortar por segundos, no es un editor cuadro a cuadro. La reproducción de originales depende del códec del navegador. La música debe cubrir todo el montaje; no se repite automáticamente. No se realiza separación de voces, reducción de ruido ni generación de vídeo.

Opcional: prueba **Guion IA** y **Estudio documental** (PDF con texto extraíble, máximo 5 documentos por estudio).

## Actualizar el laboratorio desde GitHub

No es necesario descargar el proyecto completo en cada actualización si has utilizado Git.

1. Espera a que terminen las exportaciones activas. Haz una copia de seguridad de PostgreSQL, medios y tu archivo `.env` (ver [OPERATIONS](docs/OPERATIONS.md)).
2. Detén el proyecto con **DETENER.cmd** (en Linux/macOS, `docker compose down`). No borres volúmenes.
3. Desde la raíz de tu repositorio clonado, consulta el estado y, si no tienes cambios locales pendientes, descarga los cambios de la rama actual:

```bash
git status
git pull --ff-only
```

Si tienes modificaciones propias, consérvalas en una rama o en commits locales y revisa cómo integrarlas antes de actualizar. No utilices comandos de restauración forzada para descartar tu trabajo.

4. Ejecuta nuevamente **INICIAR.cmd** en Windows o `sh iniciar.sh` en Linux/macOS. El asistente reconstruye los servicios necesarios y aplica las migraciones. Si ya tienes la configuración local preparada, también puedes reconstruir manualmente:

```bash
docker compose up -d --build
```

5. Comprueba el estado con `docker compose ps -a`. El proceso `migrate` debe terminar con código 0. Recarga el navegador con **Ctrl + F5**.

**Si descargaste sin Git:** descarga nuevamente el código desde GitHub, extrae el contenido sobre la misma carpeta del proyecto y conserva tu archivo `.env` y los datos. Después ejecuta el asistente de inicio.

**Migración a 1.0.4:** incorpora `002_media_origin.sql`, que añade el origen de medios sin eliminar archivos ni registros. No uses `docker compose down -v`: eliminaría los volúmenes persistentes y sus datos.

API: http://localhost:13000/docs · Health: http://localhost:13000/health/ready. Swagger ofrece Authorize: introduce LAB_TOKEN; las pruebas automatizadas no requieren Swagger.

## Desarrollo local — entorno virtual Python (opcional)

Docker es el entorno de ejecución de referencia del laboratorio. El entorno virtual de Python (`.venv`) complementa Docker cuando se desea trabajar directamente sobre el código del backend, utilizar el depurador de Visual Studio Code, colaborar con Codex o Claude Code y ejecutar pruebas sin reconstruir los contenedores.

**Si únicamente quieres utilizar la aplicación, puedes omitir este apartado.** No es necesario instalar Python, Node.js, PostgreSQL, Ollama ni FFmpeg directamente en el equipo para ejecutar el proyecto mediante Docker Compose.

### 1. Requisitos para el desarrollo Python fuera de Docker

- Python 3.12.
- Git (si se trabaja con el repositorio clonado).
- Visual Studio Code con la extensión Python (recomendado).
- FFmpeg y ffprobe disponibles en el `PATH` para ejecutar las pruebas multimedia en el host.
- Docker con Compose v2 para levantar el entorno completo.

Abre una terminal en la raíz del proyecto (donde se encuentran `README.md`, `compose.yaml` y los directorios `backend/` y `tests/`).

### 2. Crear y activar el entorno virtual

**Windows (PowerShell):**

```powershell
py -3.12 --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux/macOS (Bash o Zsh):**

```bash
python3.12 --version
python3.12 -m venv .venv
source .venv/bin/activate
```

Tras la activación, la terminal normalmente mostrará el prefijo `(.venv)`. Comprueba qué intérprete estás utilizando:

```bash
python --version
python -c "import sys; print(sys.executable)"
```

La ruta del intérprete debe apuntar al directorio `.venv` del proyecto. Si PowerShell bloquea el script de activación, puedes utilizar directamente `.\.venv\Scripts\python.exe` en lugar de `python` en los comandos siguientes, sin cambiar la política de ejecución del equipo.

### 3. Instalar las dependencias

Con el entorno virtual activo, ejecuta desde la raíz:

```bash
python -m pip install --upgrade pip
python -m pip install -r backend/requirements.txt
python -m pip check
```

En Linux con Python 3.12, se puede reproducir la resolución de dependencias del backend fijada para el contenedor mediante:

```bash
python -m pip install -r backend/requirements.txt -c backend/requirements.lock.txt
```

El fichero de restricciones se resolvió para Linux; para instalaciones nativas de Windows o macOS, utiliza inicialmente `requirements.txt`. Si surgen incompatibilidades, el entorno Docker sigue siendo la referencia.

### 4. Configurar Visual Studio Code

1. Abre la carpeta raíz del proyecto.
2. Pulsa `Ctrl + Shift + P` en Windows/Linux o `Cmd + Shift + P` en macOS.
3. Selecciona **Python: Select Interpreter**.
4. Escoge el intérprete de `.venv` (en Windows, `.venv/Scripts/python.exe`; en Linux/macOS, `.venv/bin/python`).
5. Abre una terminal nueva y verifica la versión de Python.

### 5. Ejecutar las pruebas locales

Comprueba que los ejecutables multimedia están disponibles:

```bash
ffmpeg -version
ffprobe -version
```

**Windows (PowerShell):**

```powershell
$env:PYTHONPATH = "backend;."
python -m unittest discover -s tests -v
```

**Linux/macOS:**

```bash
PYTHONPATH=backend:. python -m unittest discover -s tests -v
```

Estas pruebas utilizan un entorno SQLite temporal y cubren contratos de la API, validación, permisos, herramientas MCP y procesamiento multimedia sin necesidad de descargar un modelo. No sustituyen la aceptación completa con PostgreSQL 17 y Ollama en Docker.

Si no quieres instalar FFmpeg o las dependencias en el host, puedes ejecutar la misma suite en un contenedor separado, tras ejecutar el asistente de inicio:

```bash
docker compose run --rm --no-deps api python -m unittest discover -s tests -v
```

### 6. Ejecutar la aplicación y finalizar la sesión de desarrollo

Para utilizar la aplicación completa, ejecuta el asistente del **Inicio rápido**, que genera la configuración, inicia Docker Compose y prepara el modelo automáticamente. El entorno virtual del host no reemplaza los contenedores ni altera sus dependencias.

Cuando termines de trabajar localmente, puedes desactivar el entorno:

```bash
deactivate
```

### 7. Control de versiones y seguridad

Añade `.venv/` al fichero `.gitignore` si todavía no aparece. Nunca publiques el entorno virtual, las dependencias descargadas, las claves locales ni los modelos de IA. Mantén en el repositorio `requirements.txt`, el fichero de restricciones y `.env.example` sin secretos.

Comprueba las exclusiones antes de confirmar cambios:

```gitignore
.venv/
__pycache__/
*.pyc
.pytest_cache/
.env
node_modules/
dist/
```

Utiliza `git status` para revisar qué archivos se incluirán en cada commit.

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

Los volúmenes sobreviven a `down`. **No uses down -v** para resolver incidencias: eliminaría base, archivos y modelos. Git es recomendable para seguir las actualizaciones del repositorio, pero no es necesario para ejecutar el código descargado desde GitHub.

## Problemas de arranque

Si falla el inicio, abre una terminal en la raíz y ejecuta:

```bash
docker compose ps -a
docker compose logs --tail=80 api
```

- **Docker no iniciado:** abre Docker Desktop y repite el asistente.
- **LAB_TOKEN o MCP_TOKEN inválidos:** vuelve a ejecutar el asistente. Detecta claves ausentes, demasiado cortas o iguales y genera otras de forma segura.
- **PostgreSQL existente con contraseña provisional:** se conserva esa contraseña para evitar desincronizarla con la base. Antes de utilizar el laboratorio en un entorno distinto del local, cambia la contraseña dentro de PostgreSQL y en `.env` de forma coordinada. No publiques los secretos.
- **El modelo de Ollama no aparece o no se descarga:** consulta el procedimiento siguiente. Puedes seguir utilizando la edición manual mientras el modelo no esté disponible.
- **Puertos ocupados:** cambia `WEB_PORT` o `API_PORT` en `.env` y repite el arranque.

No borres volúmenes como método de diagnóstico. El servicio `migrate` termina normalmente con código 0.

### Ollama: modelo no descargado en el primer arranque

Ollama y el modelo son componentes distintos: el contenedor puede estar operativo aunque todavía no haya descargado el modelo. El modelo predeterminado del laboratorio es **qwen2.5:3b**.

El instalador está preparado para consultar los modelos disponibles y descargar el que falta. Si la descarga falla, la aplicación puede continuar en modo manual.

Si aparece el mensaje:

```text
Error: model 'qwen2.5:3b' not found
```

abre una terminal en la raíz del proyecto y sigue estos pasos:

**1. Comprueba los servicios y los modelos disponibles.**

```bash
docker compose ps
docker compose exec -T ollama ollama list
```

Si la API está en estado `healthy` y Ollama está iniciado, no es necesario reinstalar los servicios. Una lista sin modelos es normal antes de la primera descarga.

**2. Descarga el modelo local.**

```bash
docker compose exec -T ollama ollama pull qwen2.5:3b
```

Espera a que concluya la descarga. Necesitas conexión a Internet y espacio libre para almacenar el modelo. Si has cambiado `OLLAMA_MODEL` en el archivo `.env`, utiliza ese mismo nombre en el comando.

**3. Comprueba que el modelo figura en la lista.**

```bash
docker compose exec -T ollama ollama list
```

**4. Reinicia el asistente de inicio.** En Windows, haz doble clic en **INICIAR.cmd**. En Linux/macOS, ejecuta `sh iniciar.sh`. El modelo se conserva en el volumen de Docker y no es necesario volver a descargarlo en cada sesión.

Si solo quieres trabajar en modo manual, ejecuta `INICIAR.cmd -SkipModel` en Windows o `sh iniciar.sh --skip-model` en Linux/macOS. Para volver a intentar la descarga más adelante, inicia el asistente sin esa opción.

**No utilices `docker compose down -v` como solución:** eliminaría los volúmenes persistentes de PostgreSQL, medios y modelos.

## Estado de verificación

La versión 1.0.4 se ha probado con una base SQLite temporal, API FastAPI, FFmpeg real y servidor MCP. Se comprueba exportación H.264/AAC, conservación del audio original, mezcla con música, silencio en clips sin sonido, compatibilidad de audio de planes anteriores, separación de orígenes, miniaturas y eliminación con permisos y protección de referencias. La compilación de React ha finalizado correctamente. Se ha comprobado en Chromium, con FastAPI, SQLite y worker FFmpeg reales, la importación automática, miniatura, generación separada, eliminación y reproducción del MP4 final. Las pruebas anteriores de 1.0.0 con PostgreSQL 16.2 se mantienen como evidencia histórica, no como certificación de la migración 1.0.4 en PostgreSQL. El entorno de creación no dispone de Docker Engine, PostgreSQL 17 ni Ollama en ejecución; queda probar Compose y la inferencia real en el equipo del autor. Consulta [TESTING](docs/TESTING.md) y [STATUS](docs/STATUS.md).

No incluyas material audiovisual o PDF sin autorización. Consulta [LICENSE.md](LICENSE.md) antes de publicar o redistribuir el código.
