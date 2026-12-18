# Estado de la entrega — v1.0.0 (17 de diciembre de 2026)

## Evidencias obtenidas durante la generación del proyecto

| Comprobación | Resultado observado |
|---|---|
| Suite Python con SQLite temporal | 7/7 pruebas superadas |
| Suite Python con PostgreSQL 16.2 real (instancia temporal, sin Docker) | 7/7 pruebas superadas |
| Migración SQL en PostgreSQL | Aplicada correctamente |
| Pipeline multimedia con FFmpeg/ffprobe | MP4 real: 32,000 s; 720 × 1280; vídeo H.264; audio AAC; 589.502 bytes |
| Autorización, aprobación/hash y aislamiento entre proyectos | Casos válidos y rechazos verificados |
| Servidor MCP | Descubrimiento de 9 herramientas y llamada stdio real a API de prueba |
| Ollama | Respuestas simuladas: validación de JSON e identificadores; no inferencia real |
| PDF | Extracción de texto de PDF de prueba y validación de referencias; generación simulada |
| Frontend | Instalación con npm ci y compilación de producción correctas |

La prueba multimedia con PostgreSQL completó el render en aproximadamente 3 segundos en el equipo de prueba. Es un dato observado sobre clips sintéticos, no un compromiso de rendimiento. La suite contiene pruebas de diferentes contratos y caminos del sistema; no representa cobertura exhaustiva.

## Validación pendiente antes de publicar

- Docker Engine no estaba disponible en el entorno de creación: ejecutar Compose completo con PostgreSQL 17, migraciones, volúmenes y redes.
- Descargar el modelo en Ollama y ejecutar el smoke con IA real. Comprobar la calidad de las propuestas, guiones y estudios documentales.
- Verificar la navegación en un navegador de escritorio; la compilación no sustituye pruebas de interacción.
- Probar reinicios, restauración de backup, límites de recursos y archivos/códecs de los lectores.
- Revisar licencias y aprobar la del código antes de distribuir públicamente.

La estructura y las pruebas aportan una base profesional de referencia para el libro, en modalidad de laboratorio local de usuario único. No es un servicio empresarial listo para producción. Ver [TESTING.md](TESTING.md) y [RELEASES.md](RELEASES.md).
