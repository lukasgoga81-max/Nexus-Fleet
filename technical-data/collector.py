"""Import reviewed technical measurements from JSON into SQLite."""
import json
import math
import sqlite3
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent

def main():
    db = sqlite3.connect(ROOT / "catalog.sqlite")
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript((ROOT / "schema.sql").read_text())
    now = datetime.now(timezone.utc).isoformat()
    parameters = json.loads((ROOT / "parameters.json").read_text(encoding="utf-8"))
    count = 0
    with db:
        for source in json.loads((ROOT / "sources.json").read_text(encoding="utf-8")):
            db.execute("INSERT INTO sources(url,manufacturer,permission_status,permission_evidence) VALUES(?,?,?,?) ON CONFLICT(url) DO UPDATE SET manufacturer=excluded.manufacturer,permission_status=excluded.permission_status,permission_evidence=excluded.permission_evidence", (source["url"],source["manufacturer"],source["permission_status"],source.get("permission_evidence")))
    with db:
        for path in sorted((ROOT / "incoming").glob("*.json")):
            for r in json.loads(path.read_text(encoding="utf-8")):
                source = db.execute("SELECT id FROM sources WHERE url=? AND permission_status='approved'", (r["source_url"],)).fetchone()
                if not source:
                    continue
                value = float(r["value"])
                spec = parameters.get(r["parameter"])
                signed = r["parameter"] in ("center_of_gravity_x", "center_of_gravity_y", "center_of_gravity_z")
                if not spec or r["unit"] != spec["unit"] or not math.isfinite(value) or (not signed and value <= 0) or not str(r.get("configuration","")).strip() or not str(r.get("document_location","")).strip():
                    raise ValueError(f"Invalid measurement in {path}")
                key = (r["manufacturer"].strip(), r["model"].strip(), r.get("variant", "").strip())
                db.execute("INSERT OR IGNORE INTO machines(manufacturer,model,variant,category) VALUES(?,?,?,?)", (*key,r["category"]))
                mid = db.execute("SELECT id FROM machines WHERE manufacturer=? AND model=? AND variant=?",key).fetchone()[0]
                cur = db.execute("INSERT OR IGNORE INTO measurements(machine_id,source_id,parameter,value,unit,configuration,document_location,retrieved_at) VALUES(?,?,?,?,?,?,?,?)",(mid,source[0],r["parameter"],value,r["unit"],r.get("configuration",""),r.get("document_location",""),now))
                count += cur.rowcount
        db.execute("INSERT INTO collection_runs(started_at,finished_at,status,records_added,detail) VALUES(?,?,?,?,?)",(now,datetime.now(timezone.utc).isoformat(),"success",count,"Local JSON import only"))
    db.close()
    print(f"Imported {count} measurements")

if __name__ == "__main__":
    main()
