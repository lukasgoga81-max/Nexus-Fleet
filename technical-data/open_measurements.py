import json
from civil import eligible
import re
import time
import math
import urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROPS={"P2067":"overall_mass","P2043":"overall_length","P2049":"overall_width","P2048":"overall_height"}
UNITS={"Q11570":("kg",1),"Q191118":("kg",1000),"Q11573":("mm",1000),"Q174789":("mm",1),"Q174728":("mm",10)}
def main():
    path=ROOT/"discovery.json"
    if not path.exists():
        return
    candidates=[r for r in json.loads(path.read_text(encoding="utf-8")) if eligible(r)]
    target=ROOT/"open_measurements.json"
    previous=json.loads(target.read_text()) if target.exists() else []
    ids = {r["source_url"].rsplit("/", 1)[-1] for r in candidates}
    output = [r for r in previous if eligible(r) and (r.get("claim_id") or "").split("$")[0] in ids]
    success = 0
    for candidate in sorted(candidates,key=lambda c:c["source_url"])[:200]:
        qid=candidate["source_url"].rsplit("/",1)[-1]
        if not re.fullmatch(r"Q[0-9]+",qid):
            continue
        url=f"https://www.wikidata.org/wiki/Special:EntityData/{qid}.json"
        time.sleep(1)
        try:
            request=urllib.request.Request(url,headers={"User-Agent":"NexusFleetCatalog/0.1 (https://github.com/lukasgoga81-max/Nexus-Fleet)"})
            with urllib.request.urlopen(request,timeout=10) as response:
                claims=json.load(response)["entities"][qid]["claims"]
        except (OSError,ValueError,KeyError) as exc:
            print(f"{qid}: {exc}")
            continue
        success += 1
        output = [r for r in output if not r["claim_id"].startswith(qid+"$")]
        for prop,parameter in PROPS.items():
            for claim in claims.get(prop,[]):
                if claim.get("rank")=="deprecated":
                    continue
                value=claim.get("mainsnak",{}).get("datavalue",{}).get("value",{})
                if not isinstance(value,dict):
                    continue
                unit=UNITS.get(value.get("unit","").rsplit("/",1)[-1])
                if not unit or "amount" not in value:
                    continue
                if unit[0] != ("kg" if prop=="P2067" else "mm"):
                    continue
                output.append({"model_candidate":candidate["model_candidate"],"manufacturer_candidate":candidate["manufacturer_candidate"],"parameter":parameter,"value":float(value["amount"])*unit[1],"unit":unit[0],"source_url":url,"claim_id":claim.get("id"),"configuration":"unknown","review_status":"pending","license":"CC0"})
    output=list({(r["source_url"],r["claim_id"],r["parameter"],r["value"],r["unit"]):r for r in output if math.isfinite(r["value"]) and r["value"]>0}.values())
    print(f"Entities updated: {success}/{min(len(candidates),200)}")
    if candidates and not success:
        print("::warning::No live entity data returned. Keeping previous snapshot.")
    output.sort(key=lambda r:(r["source_url"],r["parameter"],str(r["claim_id"])))
    target.write_text(json.dumps(output,indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"Open measurement candidates: {len(output)}")
if __name__=="__main__":
    main()
