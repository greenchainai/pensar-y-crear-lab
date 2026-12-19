# Especificación funcional y criterios de aceptación

| ID | Requisito | Criterio observable |
|---|---|---|
| F01 | Crear/listar proyectos | ID único y recuperación PostgreSQL después de reiniciar |
| F02 | Importar multimedia | ID, hash SHA-256, tipo, duración, dimensiones y pistas; originales intactos |
| F03 | Ordenar/recortar | Segmentos positivos que pertenecen al proyecto y no exceden duración real |
| F04 | Formato de salida | Preset vertical 720p/1080p, horizontal 720p o cuadrado 720p; 24/25/30 FPS |
| F05 | Audio opcional | Una pista que cubra el montaje, ganancia lineal 0–1; audio original conservado por defecto; mezcla y silencio de clips sin audio |
| F06 | Guardar/aprobar | Documento JSON inmutable; hash exacto; solo token usuario aprueba |
| F07 | Exportar | Tarea en PostgreSQL, ejecución asíncrona, progreso, resultado validado |
| F08 | Historial | Descarga autenticada y eventos de auditoría |
| F09 | Ollama | Borrador JSON conforme a esquema y validación semántica |
| F10 | MCP | Descubrimiento, consulta, borrador y exportación aprobada; sin herramienta de aprobación |
| F11 | Guion | Manifiesto persistente de escenas consecutivas, lenguaje y continuidad |
| F12 | PDF | Selección explícita de 1–5 PDFs, extracción limitada, hallazgos con fuente/página y aviso de insuficiencia |
| F13 | Biblioteca y origen | importado/prueba/anterior; eliminar solo recursos sin referencias guardadas y con usuario autorizado |
| F14 | Línea de tiempo | miniatura JPEG de cada clip, tiempos acumulados, recortes y reordenación |
| F15 | IA de montaje | catálogo limitado a los IDs seleccionados, rechazo de IDs ajenos; sugerencia contextual |

## Contrato de plan

```json
{
  "segments":[{"media_id":"id-real","start_s":0,"end_s":8}],
  "audio":null,
  "preserve_original_audio":true,
  "output":{"preset":"vertical_720p","fps":30}
}
```

Los planes anteriores a 1.0.4 sin el campo preserve_original_audio conservan la semántica anterior (audio original descartado). Al modificarlos y guardar un nuevo borrador se puede activar esa opción.

El ID del proyecto se recibe en la ruta, no del modelo. El catálogo determina los límites. Se permite repetir clips y usar orden diferente. Mínimo un fotograma por segmento, máximo 20 segmentos y 300 s en total; se añade relleno visual conservando la proporción. Se rechazan archivos dañados o no compatibles. El máximo de subida individual es 256 MiB (PDF: 15 MiB). La duración máxima de multimedia es 3600 s. Se admite 60 recursos por proyecto; el límite es de uso local, no una cuota robusta multiusuario.

No se ejecuta una cadena de shell. FFmpeg recibe argumentos fijos y rutas del catálogo. La salida solo se publica después de comprobar dimensiones, audio y duración; tolerancia por redondeo de fotograma, objetivo del ejemplo de cuatro clips: ±0,1 s. La cola limita las solicitudes activas y evita duplicar una exportación activa del mismo plan.

## Estado de la tarea
`queued → running → succeeded | failed`. Un fallo es terminal. Si se detiene el único trabajador, el siguiente arranque marca tareas en ejecución como interrumpidas; es posible pedir otra exportación. No se declara éxito ante una salida parcial.

## Estudio documental
Máximo 20 páginas y 3500 caracteres de texto por PDF, hasta cinco documentos; contexto acotado y declaración de extracción parcial. PDF escaneado, cifrado o ilegible se notifica; sin OCR. La validación comprueba que las referencias de hallazgos corresponden a fragmentos reales, no demuestra que la interpretación sea correcta. El resultado diferencia hallazgos, contradicciones, recomendaciones y datos ausentes.
