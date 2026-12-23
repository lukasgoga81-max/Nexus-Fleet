"""Discover candidate machinery models from Wikidata; not engineering data."""
import json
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
LIMIT 100
"""
def main():
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": QUERY, "format": "json"})
    request = urllib.request.Request(url, headers={"User-Agent":"NexusFleetCatalog/0.1 (https://github.com/lukasgoga81-max/Nexus-Fleet)", "Accept":"application/sparql-results+json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        rows = json.load(response)["results"]["bindings"]
    records = [{"source_url":r["item"]["value"],"model_candidate":r["itemLabel"]["value"],"manufacturer_candidate":r["makerLabel"]["value"],"review_status":"pending","license":"CC0"} for r in rows]
    target = ROOT / "discovery.json"
    previous = json.loads(target.read_text(encoding="utf-8")) if target.exists() else []
    merged = {r["source_url"]: r for r in previous}
    for record in records:
        merged.setdefault(record["source_url"], record)
    target.write_text(json.dumps(sorted(merged.values(),key=lambda r:r["source_url"]),ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Discovered {len(records)} unverified candidates")
if __name__ == "__main__":
    main()
