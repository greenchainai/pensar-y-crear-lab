# Cambios del proyecto
## 1.0.4 — 2026-12-19 (edición intuitiva y audio original)
- Biblioteca separada por origen: importados, prueba y recursos anteriores sin origen conocido; migración 002, no destructiva.
- Importación con incorporación automática opcional, generación de prueba separada y eliminación autorizada con protección de planes/estudios.
- Línea de tiempo con miniaturas auténticas y duración acumulada; controles de orden y recorte existentes.
- FFmpeg conserva audio original por defecto en planes nuevos, mezcla música con ganancia y rellena segmentos silenciosos; se respeta la semántica de planes anteriores.
- Asistente sin prompt fijo, sugerencia contextual y catálogo restringido a la selección; validación del resultado.
- Docker: nueva imagen backend y aplicación de la migración durante el arranque.
- Pruebas: suite SQLite/FFmpeg y navegador con API y worker reales; pendiente aceptación con PostgreSQL 17/Docker/Ollama.

## 1.0.3 — 2026-12-19 (reproducción y flujo de montaje)
- Vista previa vertical sin recortes y controles de reproducción accesibles.
- Acción Crear vídeo MP4: valida el plan, solicita aprobación humana, guarda el borrador cuando procede y encola la exportación.
- Reproducción del resultado en Exportaciones, además de la descarga; se puede vaciar la selección del montaje sin borrar los recursos.
- README: guía paso a paso, diferencia entre IA y renderizado, actualización y límites de audio.
- Verificación: compilación React y prueba Chromium con API simulada y vídeo WebM reproducible. Pendiente aceptación del MP4 real sobre Docker en Windows.

## 1.0.2 — 2026-12-19 (corrección de arranque Ollama)
- El primer arranque consulta el catálogo de modelos y descarga el requerido si no está presente, sin tratar un catálogo vacío como error.
- Se controlan los códigos de salida de Ollama y la salida estándar de error de PowerShell; un fallo de descarga no impide abrir la edición manual.
- Corrección pendiente de probar en Windows con Docker y Ollama reales.

## 1.0.1 — 2026-12-19 (parche de arranque, candidato)
- Lanzadores INICIAR.cmd y DETENER.cmd para Windows; iniciar.sh para Linux/macOS.
- Configuración automática: creación de credenciales para instalaciones nuevas y reparación de tokens de ejemplo.
- Conservación de credenciales de PostgreSQL si ya existe un volumen; se evita el borrado de datos.
- Descarga del modelo solo si falta y apertura de la interfaz tras el arranque.
- README: instalación simplificada y resolución de problemas. El entorno virtual sigue siendo opcional.
- Verificación: lógica de configuración y arranque shell con Docker simulado; pendiente validación real de PowerShell, Docker y Ollama.

## 1.0.0 — 2026-12-17
- Primera implementación de Pensar y Crear Lab, alineada con el capítulo 8.
- Docker Compose, PostgreSQL, FastAPI, React, worker FFmpeg, Ollama y adaptador MCP.
- Proyectos, importación, montaje, borradores aprobables, exportación y auditoría.
- Generación de guion y estudio documental acotado con IA local.
- Documentación de arquitectura, funciones, seguridad, pruebas y prompts.
- Estado: candidato pendiente de aceptación integrada Docker/Ollama.
