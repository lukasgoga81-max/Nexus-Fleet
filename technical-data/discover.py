"""Discover candidate machinery models from Wikidata; not engineering data."""
import json
from civil import eligible
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUERY = """
SELECT DISTINCT ?item ?itemLabel ?makerLabel WHERE {
  ?item wdt:P31 wd:KIND; wdt:P176 ?maker.
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,sk". }
}
ORDER BY ?item ?makerLabel
LIMIT 100
"""
def main():
    trial = os.getenv("CATALOG_TRIAL") == "true"
    deadline = time.monotonic() + (int(os.getenv("CATALOG_SECONDS", "600")) if trial else 150)
    target = ROOT / "discovery.json"
    previous = json.loads(target.read_text(encoding="utf-8")) if target.exists() else []
    merged = {r["source_url"]:r for r in previous if eligible(r)}
    kinds = ("road", "Q904170", "Q182661", "Q217416", "Q913743")
    queries = [(kind, 0) for kind in kinds]
    successful = 0
    for kind, offset in queries:
        if kind == "road":
            query = QUERY.replace("?item wdt:P31 wd:KIND; wdt:P176 ?maker.", """
              VALUES ?label { "Wirtgen"@en "Wirtgen GmbH"@de "Wirtgen Group"@en
                              "Kleemann"@en "Dynapac"@en "BOMAG"@en }
              ?maker rdfs:label ?label.
              ?item wdt:P176 ?maker.
            """)
        else:
            query = QUERY.replace("KIND", kind)
        query += f" OFFSET {offset}"
        remaining = deadline - time.monotonic()
        if remaining < 5:
            break
        url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query":query,"format":"json"})
        request = urllib.request.Request(url,headers={"User-Agent":"NexusFleetCatalog/0.1 (https://github.com/lukasgoga81-max/Nexus-Fleet)","Accept":"application/sparql-results+json"})
        try:
            with urllib.request.urlopen(request,timeout=min(45,remaining)) as response:
                rows = json.load(response)["results"]["bindings"]
        except (OSError,ValueError) as exc:
            print(f"::warning::Discovery request failed for {kind}: {exc}")
            time.sleep(3)
            continue
        successful += 1
        for r in rows:
            record = {"source_url":r["item"]["value"],"model_candidate":r["itemLabel"]["value"],"manufacturer_candidate":r["makerLabel"]["value"],"review_status":"pending","license":"CC0"}
            if eligible(record):
                merged.setdefault(record["source_url"],record)
        target.write_text(json.dumps(sorted(merged.values(),key=lambda r:r["source_url"]),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"Batch: {len(rows)}; total unique: {len(merged)}")
        if trial and len(rows) == 100 and offset < 1900:
            queries.append((kind, offset + 100))
        if trial:
            time.sleep(min(5,max(0,deadline-time.monotonic())))
    print(f"Discovery batches: {successful}/{len(queries)}")
    if not successful:
        raise RuntimeError("No successful discovery requests")
    print(f"New candidates: {len(merged)-len(previous)}; total: {len(merged)}")
if __name__ == "__main__":
    main()
