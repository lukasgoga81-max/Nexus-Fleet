"""Isolated reference data. Never populate machines or measurements from this table."""
import csv
from decimal import Decimal
import re

URL = "https://api.army.mil/e2/c/downloads/2025/08/28/938ee3d2/tb-55-46-1-2023.pdf"


def load_references(db, path):
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if not rows:
        raise ValueError("Empty reference snapshot")
    records = []
    for r in rows:
        if not re.fullmatch(r"[A-Z][0-9]{5}-[0-9]{2}", r["lin_index"]):
            raise ValueError("Invalid reference index")
        dims = [int(r[k]) for k in ("length_in", "width_in", "height_in")]
        mass = int(r["mass_lb"])
        if min(*dims, mass, int(r["page"])) <= 0 or not all(
                r[k].strip() for k in ("model", "category", "configuration")):
            raise ValueError("Incomplete reference")
        records.append((URL, "2023-02-01", "D-" + r["page"], r["lin_index"],
                        r["category"], r["model"], r["configuration"], *dims, mass,
                        *(round(x * Decimal("25.4")) for x in dims),
                        round(mass * Decimal("0.45359237"))))
    db.execute("DELETE FROM reference_candidates WHERE source_url=? AND revision='2023-02-01'", (URL,))
    db.executemany("""INSERT INTO reference_candidates
        (source_url,revision,page,lin_index,category,model,configuration,
         length_in,width_in,height_in,mass_lb,length_mm,width_mm,height_mm,mass_kg)
        VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", records)
    return len(records)
