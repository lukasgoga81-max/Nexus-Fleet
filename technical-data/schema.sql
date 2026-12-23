PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS sources (
 id INTEGER PRIMARY KEY,
 url TEXT NOT NULL UNIQUE,
 manufacturer TEXT NOT NULL,
 permission_status TEXT NOT NULL DEFAULT 'pending' CHECK(permission_status IN ('pending','approved','denied')),
 permission_evidence TEXT,
 CHECK(permission_status <> 'approved' OR permission_evidence IS NOT NULL)
);
CREATE TABLE IF NOT EXISTS machines (
 id INTEGER PRIMARY KEY,
 manufacturer TEXT NOT NULL,
 model TEXT NOT NULL,
 variant TEXT NOT NULL DEFAULT '',
 category TEXT NOT NULL,
 UNIQUE(manufacturer,model,variant)
);
CREATE TABLE IF NOT EXISTS measurements (
 id INTEGER PRIMARY KEY,
 machine_id INTEGER NOT NULL REFERENCES machines(id),
 source_id INTEGER NOT NULL REFERENCES sources(id),
 parameter TEXT NOT NULL,
 value REAL NOT NULL,
 unit TEXT NOT NULL CHECK(unit IN ('kg','mm','N')),
 configuration TEXT NOT NULL DEFAULT '',
 document_location TEXT NOT NULL DEFAULT '',
 retrieved_at TEXT NOT NULL,
 review_status TEXT NOT NULL DEFAULT 'pending' CHECK(review_status IN ('pending','verified','rejected')),
 UNIQUE(machine_id,source_id,parameter,configuration,document_location,value,unit)
);
CREATE INDEX IF NOT EXISTS measurements_machine ON measurements(machine_id,parameter);
CREATE TABLE IF NOT EXISTS collection_runs (
 id INTEGER PRIMARY KEY,
 started_at TEXT NOT NULL,
 finished_at TEXT,
 status TEXT NOT NULL,
 records_added INTEGER NOT NULL DEFAULT 0,
 detail TEXT
);

CREATE TABLE IF NOT EXISTS document_versions (
 id INTEGER PRIMARY KEY,
 source_id INTEGER NOT NULL REFERENCES sources(id),
 document TEXT NOT NULL,
 revision TEXT NOT NULL,
 digest TEXT NOT NULL,
 UNIQUE(source_id,document,revision,digest)
);
CREATE TABLE IF NOT EXISTS measurement_origins (
 measurement_id INTEGER PRIMARY KEY REFERENCES measurements(id),
 version_id INTEGER NOT NULL REFERENCES document_versions(id),
 location TEXT NOT NULL
);
PRAGMA user_version=2;

