# Registro de decisiones (ADR)

| ID | Decisión | Motivo / consecuencia |
|---|---|---|
| ADR-01 | Docker Compose obligatorio | Reproducibilidad local, sin instalación de servicios en host |
| ADR-02 | PostgreSQL + volumen archivos | Relaciones persistentes, sin guardar vídeos en DB |
| ADR-03 | Un worker y cola SQL | Menos componentes; no escalar worker sin implementar leases |
| ADR-04 | Planes JSON inmutables con hash | Trazabilidad y aprobación vinculada al contenido |
| ADR-05 | FFmpeg normaliza cada clip | Salida uniforme, conserva proporción mediante padding |
| ADR-06 | Ollama y esquema JSON | No llama directamente al shell, API valida |
| ADR-07 | MCP stdio SDK v1 fijado | Evita publicar servidor e integra con SDK probado; v2 futura |
| ADR-08 | Dos tokens locales | Separa usuario del agente; no sustituye autenticación multiusuario |
| ADR-09 | PDF acotado sin vectores ni OCR | Extensión pequeña y trazable, no RAG indexado |
| ADR-10 | Licencia pendiente del autor | No atribuir una licencia pública sin su decisión |
| ADR-11 | Origen de medios explícito y eliminación protegida | Los archivos anteriores no se clasifican por nombre; se conservan referencias históricas |
| ADR-12 | Audio original predeterminado en nuevos planes | PCM intermedio para concat; AAC final; planes antiguos mantienen su semántica |
