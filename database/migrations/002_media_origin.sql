ALTER TABLE media_assets ADD COLUMN origin TEXT NOT NULL DEFAULT 'legacy' CHECK(origin IN ('legacy','imported','demo'));
