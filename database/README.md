# PostgreSQL
Migraciones ordenadas por nombre en migrations/. El servicio migrate las ejecuta antes de API y worker, en una transacción protegida por pg_advisory_xact_lock. No añadas SQL dinámico procedente del usuario ni edites migraciones aplicadas: crea otra migración numerada. Para backup y recuperación coordinada de DB + multimedia, docs/OPERATIONS.md.
