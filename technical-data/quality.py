"""Report configuration completeness and conflicting values; never auto-approve."""
import sqlite3
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REQUIRED={"transport_mass","transport_length","transport_width","transport_height"}
def assess(rows):
    groups={}
    for mid,config,param,value,status in rows:
        groups.setdefault((mid,config),{}).setdefault(param,[]).append((value,status))
    result=[]
    for (mid,config),params in groups.items():
        conflicts=sorted(k for k,v in params.items() if len({x[0] for x in v})>1)
        verified={k for k,v in params.items() if all(x[1]=="verified" for x in v)}
        result.append({"machine_id":mid,"configuration":config,"missing":sorted(REQUIRED-params.keys()),"unverified":sorted(REQUIRED-verified),"conflicts":conflicts,"dimensions_verified":REQUIRED<=verified and not conflicts,"engineering_ready":False})
    return result
def main():
    with sqlite3.connect(ROOT/"catalog.sqlite") as db:
        rows=db.execute("SELECT machine_id,configuration,parameter,value,review_status FROM measurements WHERE review_status != 'rejected'").fetchall()
    report=assess(rows)
    (ROOT/"quality-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Configurations: {len(report)}; verified dimensions: {sum(r['dimensions_verified'] for r in report)}")
if __name__=="__main__":
    main()
