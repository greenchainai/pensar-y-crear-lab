# Instrucciones compartidas para agentes de desarrollo

## Lee primero
1. README.md, docs/PROJECT.md y docs/SPECIFICATIONS.md.
2. docs/ARCHITECTURE.md, docs/API_INVENTORY.md y docs/SECURITY.md.
3. docs/STATUS.md, docs/TESTING.md y docs/DECISIONS.md.
4. Si la tarea afecta IA o integración MCP, docs/OLLAMA.md y docs/MCP.md.

## Reglas
- No cambies el alcance ni sustituyas Docker/PostgreSQL/FastAPI/React/Ollama sin autorización.
- Analiza primero los archivos y el estado. Explica qué parte cambiarás; implementa un cambio pequeño verificable.
- No leas ni publiques .env ni secretos; no montes socket Docker, no uses rutas arbitrarias.
- Planes inmutables; nunca apruebes desde IA/MCP. No permitir SQL/shell libres. Mantén la separación de autorización.
- Preserva originales y datos persistentes. No ejecutes down -v ni borrados sin permiso explícito.
- Cambios de schema mediante una nueva migración; no reescribir migraciones ya entregadas.
- Evita dependencias innecesarias. Actualiza inventario, pruebas, CHANGELOG y documentación si cambia un contrato.
- Distingue lo comprobado de lo pendiente. No presentes una acción no ejecutada como resultado.

## Verificación
Tras un cambio de backend: suite aislada, smoke en Docker si disponible, pruebas negativas de permisos.
Tras un cambio web: npm ci, npm run build, prueba UI sobre Docker.
Tras un cambio MCP: catálogo, permisos y llamada real por stdio.
Tras un cambio IA: respuestas simuladas válidas/inválidas y smoke --ai con modelo real.

Entrega: resumen de cambios, archivos afectados, pruebas ejecutadas con resultados, riesgos y siguientes pasos. Si no puedes ejecutar Docker, dilo. No hagas commit ni publiques automáticamente.
