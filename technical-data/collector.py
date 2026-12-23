"""Transactional catalog import. Source permissions are refreshed on each run."""
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3
from contextlib import closing
from units import normalize
from references import load_references

ROOT = Path(__file__).resolve().parent


def required(row, key):
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing {key}")
    return value.strip()


def inputs(root):
    for path in sorted((root / "incoming").glob("*")):
        if path.suffix == ".json":
            yield from json.loads(path.read_text(encoding="utf-8"))
        elif path.suffix == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as stream:
                yield from csv.DictReader(stream, delimiter=";")


def insert(db, row, now):
    source = db.execute("SELECT id,manufacturer FROM sources WHERE url=? AND permission_status='approved'",
                        (required(row, "source_url"),)).fetchone()
    if not source:
        return None
    brand = required(row, "manufacturer")
    if source[1] != brand and not row["source_url"].startswith("company://"):
        raise ValueError("Source manufacturer mismatch")
    key = brand, required(row, "model"), row.get("variant", "").strip()
    category = required(row, "category")
    config = required(row, "configuration")
    location = required(row, "document_location")
    document = row.get("document_url") or row.get("file") or required(row, "document")
    revision = required(row, "revision")
    param = required(row, "parameter")
    value, unit = normalize(param, row["value"], row["unit"], row.get("decimal") or ".")
    db.execute("INSERT OR IGNORE INTO machines(manufacturer,model,variant,category) VALUES(?,?,?,?)",
               (*key, category))
    mid, existing = db.execute("SELECT id,category FROM machines WHERE manufacturer=? AND model=? AND variant=?", key).fetchone()
    if existing != category:
        raise ValueError(f"Category mismatch for {key}")
    version = source[0], document, revision, row.get("digest", "")
    db.execute("INSERT OR IGNORE INTO document_versions(source_id,document,revision,digest) VALUES(?,?,?,?)", version)
    vid = db.execute("SELECT id FROM document_versions WHERE source_id=? AND document=? AND revision=? AND digest=?", version).fetchone()[0]
    cur = db.execute("""INSERT OR IGNORE INTO measurements
        (machine_id,source_id,parameter,value,unit,configuration,document_location,retrieved_at)
        VALUES(?,?,?,?,?,?,?,?)""", (mid, source[0], param, value, unit, config, f"v{vid}: {location}", now))
    if cur.rowcount:
        db.execute("INSERT INTO measurement_origins VALUES(?,?,?)", (cur.lastrowid, vid, location))
    return cur.rowcount


def main(root=ROOT):
    now = datetime.now(timezone.utc).isoformat()
    sources = json.loads((root / "sources.json").read_text(encoding="utf-8"))
    stats = dict(added=0, duplicates=0, skipped=0, approved=0, sources=len(sources))
    with closing(sqlite3.connect(root / "catalog.sqlite")) as db:
        db.executescript((root / "schema.sql").read_text(encoding="utf-8"))
        with db:
            if (root / "tb2023.csv").is_file():
                stats["references"] = load_references(db, root / "tb2023.csv")
            db.execute("UPDATE sources SET permission_status='pending' WHERE permission_status='approved'")
            for s in sources:
                if s["permission_status"] == "approved":
                    required(s, "permission_evidence")
                    stats["approved"] += 1
                db.execute("""INSERT INTO sources(url,manufacturer,permission_status,permission_evidence)
                    VALUES(?,?,?,?) ON CONFLICT(url) DO UPDATE SET manufacturer=excluded.manufacturer,
                    permission_status=excluded.permission_status,permission_evidence=excluded.permission_evidence""",
                    (s["url"], s["manufacturer"], s["permission_status"], s.get("permission_evidence")))
            for row in inputs(root):
                result = insert(db, row, now)
                stats[{None: "skipped", 0: "duplicates", 1: "added"}[result]] += 1
            db.execute("INSERT INTO collection_runs(started_at,finished_at,status,records_added,detail) VALUES(?,?,?,?,?)",
                       (now, datetime.now(timezone.utc).isoformat(), "success", stats["added"], json.dumps(stats)))
    print(stats)
    return stats


if __name__ == "__main__":
    main()
