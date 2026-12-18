from pathlib import Path
from .db import tx, now

def migrate(path=None):
    base=Path(__file__).resolve()
    container=base.parents[1] / "database" / "migrations"
    source=base.parents[2] / "database" / "migrations"
    migrations=Path(path) if path else (container if container.is_dir() else source)
    if not migrations.is_dir():
        raise RuntimeError("No se encuentra el directorio de migraciones")
    with tx() as db:
        if not db.sqlite:
            db.execute("SELECT pg_advisory_xact_lock(9172301)")
        db.execute("CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TEXT NOT NULL)")
        for f in sorted(migrations.glob("*.sql")):
            if db.one("SELECT version FROM schema_migrations WHERE version=?", (f.name,)):
                continue
            for stmt in f.read_text(encoding="utf-8").split(";"):
                if stmt.strip(): db.execute(stmt.strip())
            db.execute("INSERT INTO schema_migrations VALUES (?,?)",(f.name,now()))
    print("Migraciones aplicadas")

if __name__ == "__main__":
    migrate()
