"""Discover candidate machinery models from Wikidata; not engineering data."""
import json
import os
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
QUERY = """
SELECT DISTINCT ?item ?itemLabel ?makerLabel WHERE {
  VALUES ?kind { wd:Q182661 wd:Q184276 }
  ?item wdt:P31 ?kind; wdt:P176 ?maker.
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en,sk". }
}
ORDER BY ?item ?makerLabel
LIMIT 100
"""
def main():
    trial = os.getenv("CATALOG_TRIAL") == "true"
    deadline = time.monotonic() + (int(os.getenv("CATALOG_SECONDS", "600")) if trial else 60)
    target = ROOT / "discovery.json"
    previous = json.loads(target.read_text(encoding="utf-8")) if target.exists() else []
    merged = {r["source_url"]:r for r in previous}
    queries = [QUERY]
    if trial:
        queries += [QUERY.replace("VALUES ?kind { wd:Q182661 wd:Q184276 }", f"VALUES ?kind {{ wd:{kind} }}") for kind in ("Q182661","Q184276","Q187491","Q1301433","Q170021","Q1058555")]
    allowed = ("caterpillar","komatsu","liebherr","volvo","jcb","sany","takeuchi","hitachi","kubota","develon","doosan","bobcat","wirtgen","bomag","hamm","goldhofer","faymonville","nooteboom","metso","kleemann","bell equipment","rokbak")
    if trial:
        queries += [q.replace("LIMIT 100", f"LIMIT 100 OFFSET {offset}") for offset in range(100, 2000, 100) for q in list(queries)]
    for query in queries:
        remaining = deadline - time.monotonic()
        if remaining < 5:
            break
        url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query":query,"format":"json"})
        request = urllib.request.Request(url,headers={"User-Agent":"NexusFleetCatalog/0.1 (https://github.com/lukasgoga81-max/Nexus-Fleet)","Accept":"application/sparql-results+json"})
        try:
            with urllib.request.urlopen(request,timeout=min(45,remaining)) as response:
                rows = json.load(response)["results"]["bindings"]
        except (OSError,ValueError) as exc:
            print(f"Discovery request failed: {exc}")
            if trial:
                time.sleep(min(10,max(0,deadline-time.monotonic())))
                continue
            raise
        for r in rows:
            record = {"source_url":r["item"]["value"],"model_candidate":r["itemLabel"]["value"],"manufacturer_candidate":r["makerLabel"]["value"],"review_status":"pending","license":"CC0"}
            maker = record["manufacturer_candidate"].casefold()
            if any(name in maker for name in allowed):
                merged.setdefault(record["source_url"],record)
        target.write_text(json.dumps(sorted(merged.values(),key=lambda r:r["source_url"]),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
        print(f"Batch: {len(rows)}; total unique: {len(merged)}")
        if trial:
            time.sleep(min(5,max(0,deadline-time.monotonic())))
    if not target.exists():
        raise RuntimeError("No successful discovery requests")
    print(f"New candidates: {len(merged)-len(previous)}; total: {len(merged)}")
if __name__ == "__main__":
    main()
