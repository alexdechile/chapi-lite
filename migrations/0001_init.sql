-- Esquema inicial de chapi-db (D1 / SQLite)

CREATE TABLE IF NOT EXISTS checks (
  id TEXT PRIMARY KEY,
  rut TEXT NOT NULL,
  name TEXT NOT NULL,
  score_value REAL NOT NULL,
  score_label TEXT NOT NULL,
  data_json TEXT NOT NULL,
  fuentes_json TEXT NOT NULL,
  created_by TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_checks_rut_created ON checks (rut, created_at DESC);

CREATE TABLE IF NOT EXISTS internal_notes (
  id TEXT PRIMARY KEY,
  rut TEXT NOT NULL,
  tipo TEXT NOT NULL,
  detalle TEXT NOT NULL,
  monto INTEGER,
  created_by TEXT NOT NULL,
  created_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_notes_rut_created ON internal_notes (rut, created_at DESC);

CREATE TABLE IF NOT EXISTS concursal_index (
  id TEXT PRIMARY KEY,
  rut TEXT NOT NULL,
  nombre TEXT NOT NULL,
  tipo_procedimiento TEXT NOT NULL,
  rol TEXT,
  tribunal TEXT,
  fecha_publicacion TEXT,
  updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_concursal_rut ON concursal_index (rut);
