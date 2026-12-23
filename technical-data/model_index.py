"""Model identifiers and links only. Never infer configuration or measurements."""
import csv
import json
from urllib.parse import urlsplit
from civil import eligible

BRANDS = {"J.C. Bamford Excavators": "JCB", "Liebherr Group": "Liebherr",
          "KTEG GmbH": "KTEG", "Komatsu Limited": "Komatsu",
          "Caterpillar Inc.": "Caterpillar", "Takeuchi Manufacturing": "Takeuchi"}


def refresh(db, root):
    path = root / "civil-models.csv"
    if not path.exists():
        return 0
    with path.open(encoding="utf-8", newline="") as stream:
        index = {}
        for row in csv.DictReader(stream):
            brand, model = row["manufacturer"].strip(), row["model"].strip()
            url = urlsplit(row["url"])
            if not brand or not model or not row["category"] or url.scheme != "https" or not url.hostname:
                raise ValueError(f"Invalid model entry: {row}")
            key = brand.casefold(), model.casefold()
            if key in index:
                raise ValueError(f"Duplicate model: {key}")
            index[key] = brand, model, row["category"], row["url"]
    refs = root / "road-reference.json"
    if refs.exists():
        db.execute("""CREATE TABLE IF NOT EXISTS road_reference(
            brand TEXT, model TEXT, source TEXT NOT NULL, facts TEXT NOT NULL,
            PRIMARY KEY(brand,model))""")
        db.execute("DELETE FROM road_reference")
        for item in json.loads(refs.read_text(encoding="utf-8")):
            key = item["brand"].casefold(), item["model"].casefold()
            index[key] = item["brand"], item["model"], item["group"], item["source"]
            db.execute("INSERT INTO road_reference VALUES(?,?,?,?)",
                       (item["brand"],item["model"],item["source"],json.dumps(item,ensure_ascii=False)))
    for row in json.loads((root / "discovery.json").read_text(encoding="utf-8")):
        if not eligible(row):
            continue
        brand = BRANDS.get(row["manufacturer_candidate"], row["manufacturer_candidate"])
        model = row["model_candidate"].strip()
        if model.casefold().startswith(brand.casefold() + " "):
            model = model[len(brand):].strip()
        index.setdefault((brand.casefold(), model.casefold()),
                         (brand, model, "unclassified", row["source_url"]))
    db.execute("DELETE FROM civil_model_index")
    db.executemany("INSERT INTO civil_model_index VALUES(?,?,?,?)", index.values())
    return len(index)
