CREATE TABLE IF NOT EXISTS projects (
 id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
 created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS media_assets (
 id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
 name TEXT NOT NULL, kind TEXT NOT NULL CHECK(kind IN ('video','audio','pdf')),
 storage_key TEXT NOT NULL UNIQUE, size_bytes BIGINT NOT NULL CHECK(size_bytes > 0),
 sha256 TEXT NOT NULL, meta_json TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_media_project ON media_assets(project_id, created_at);
CREATE TABLE IF NOT EXISTS edit_plans (
 id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
 plan_json TEXT NOT NULL, plan_hash TEXT NOT NULL, source TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('draft','approved')), duration_s DOUBLE PRECISION NOT NULL,
 created_at TEXT NOT NULL, approved_at TEXT
);
CREATE INDEX IF NOT EXISTS idx_plan_project ON edit_plans(project_id, created_at);
CREATE TABLE IF NOT EXISTS render_jobs (
 id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
 plan_id TEXT NOT NULL REFERENCES edit_plans(id), plan_hash TEXT NOT NULL,
 status TEXT NOT NULL CHECK(status IN ('queued','running','succeeded','failed')),
 progress INTEGER NOT NULL DEFAULT 0 CHECK(progress BETWEEN 0 AND 100),
 created_at TEXT NOT NULL, started_at TEXT, finished_at TEXT,
 output_key TEXT, result_json TEXT, error TEXT
);
CREATE INDEX IF NOT EXISTS idx_jobs_queue ON render_jobs(status, created_at);
CREATE INDEX IF NOT EXISTS idx_jobs_project ON render_jobs(project_id, created_at);
CREATE TABLE IF NOT EXISTS audit_events (
 id TEXT PRIMARY KEY, project_id TEXT REFERENCES projects(id), actor TEXT NOT NULL,
 event TEXT NOT NULL, target_id TEXT, detail_json TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_project ON audit_events(project_id, created_at);
CREATE TABLE IF NOT EXISTS document_studies (
 id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id), title TEXT NOT NULL,
 request_json TEXT NOT NULL, result_json TEXT NOT NULL, created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS creative_manifests (
 id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id),
 manifest_json TEXT NOT NULL, created_at TEXT NOT NULL
);
