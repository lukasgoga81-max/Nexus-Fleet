"""Report configuration completeness and conflicting values; never auto-approve."""
import os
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
        rows=db.execute("SELECT machine_id,configuration,parameter,value,review_status FROM measurements JOIN sources ON sources.id=source_id WHERE permission_status='approved' AND review_status != 'rejected'").fetchall()
        stats = json.loads(db.execute("SELECT detail FROM collection_runs ORDER BY id DESC LIMIT 1").fetchone()[0])
    report=assess(rows)
    summary = (f"### Technical catalog\nApproved sources: {stats['approved']}/{stats['sources']}  \n"
               f"Added: {stats['added']} · Duplicate: {stats['duplicates']} · Skipped: {stats['skipped']}  \n"
               f"Configurations: {len(report)} · Conflicting: {sum(bool(r['conflicts']) for r in report)} · "
               f"Verified transport data: {sum(r['dimensions_verified'] for r in report)}\n")
    summary += f"Separate military reference rows (unverified): {stats.get('references', 0)}\n"
    if not rows:
        summary += "No active measurements. Check source approvals, input files and extraction.\n"
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as stream:
            stream.write(summary)
    print(summary)
    (ROOT/"quality-report.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Configurations: {len(report)}; verified dimensions: {sum(r['dimensions_verified'] for r in report)}")
if __name__=="__main__":
    main()
