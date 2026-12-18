# IA local — Ollama

Imagen Docker seleccionada: ollama/ollama:0.40.23 (etiqueta estable disponible al 17/12/2026, pendiente de arranque en el equipo del autor). Modelo inicial configurable: `qwen2.5:3b`. Es una elección ligera para experimentar, no una garantía de calidad. La descarga es explícita y requiere conexión a Internet; el volumen modeldata persiste.

```bash
docker compose exec -T ollama ollama pull qwen2.5:3b
docker compose exec -T ollama ollama list
docker compose logs ollama
```

Para otro modelo que admita respuestas JSON estructuradas, cambia OLLAMA_MODEL en .env, ejecuta el pull con ese nombre y `docker compose up -d api`. No cambies modelo mientras una generación esté en curso. El modelo no forma parte del ZIP. CPU por defecto; la configuración GPU depende de hardware y Docker, no se presupone.

## Flujo y límites
La API envía a `/api/chat` el esquema Pydantic en format, un mensaje de sistema corto y los datos necesarios. Respuesta no streaming; temperatura baja, contexto configurado de 8192 tokens y límite de generación. La solicitud tiene timeout de 210 s. El modelo propone un contenido, el backend lo valida. Un resultado inválido o un ID inventado produce error, no ejecución. No existe simulación silenciosa de IA si el servicio falta.

### Prompts sugeridos
- Plan: «Usa clip-01.mp4 durante 8 segundos, sin audio, formato vertical 720p.»
- Plan completo: «Ordena clip-01 a clip-04, usa la pista audio-01 con volumen 25% y formato vertical 1080p.»
- Guion: «Cuatro escenas de 8 segundos, una voz por escena, una acción clara y un cierre. Español, continuidad visual y sonora.»
- Estudio: «Resume las diferencias entre documentos. Cita página y fuente, separa hechos y recomendaciones.»

Revisa fuente y salida. Un modelo pequeño puede no respetar la intención pese a producir JSON válido; usa el modo manual si no resulta fiable. Los agentes MCP externos pueden usar Ollama u otro modelo compatible, pero su integración depende del cliente elegido. El panel local no se anuncia como host MCP autónomo.

## Diagnóstico
Estado en la cabecera UI y `GET /api/v1/ai/status`: servidor accesible, modelos instalados y modelo elegido. 503 = servicio/modelo no disponible. 504 = plazo. 422 = resultado inválido o datos insuficientes. Si la máquina no puede alojar el modelo, usa uno más pequeño o sigue el montaje manual.

Fuentes técnicas: https://docs.ollama.com/docker ; https://docs.ollama.com/api/chat ; https://docs.ollama.com/capabilities/structured-outputs
