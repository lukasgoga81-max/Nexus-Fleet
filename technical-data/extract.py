"""Extract review candidates from authorized local documents; never auto-verify."""
import json
import re
import subprocess
from pathlib import Path
from html.parser import HTMLParser

ROOT = Path(__file__).resolve().parent
PATTERNS = {
    "transport_mass": r"transport (?:weight|mass)",
    "operating_mass": r"operating (?:weight|mass)",
    "transport_length": r"transport length",
    "transport_width": r"transport width",
    "transport_height": r"transport height",
}
NUMBER = r"([0-9]+(?:[ ,][0-9]{3})*(?:\.[0-9]+)?)"
class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data)
    def handle_starttag(self, tag, attrs):
        if tag in {"tr","p","div","br","li"}:
            self.parts.append("\n")
def pages(path):
    if path.suffix.lower() == ".pdf":
        result = subprocess.run(["pdftotext","-layout",str(path),"-"],check=True,capture_output=True,timeout=60)
        return result.stdout.decode("utf-8",errors="replace").split("\f")
    if path.suffix.lower() in {".html",".htm"}:
        parser = HTMLText()
        parser.feed(path.read_text(encoding="utf-8"))
        return [" ".join(parser.parts)]
    raise ValueError("Unsupported document format")
def extract(text, page, meta):
    for line in text.splitlines():
        for parameter, label in PATTERNS.items():
            match = re.fullmatch(r"\s*"+label+r"\s*[:=]?\s*"+NUMBER+r"\s*(kg|t|mm|m)\s*",line,re.I)
            if not match:
                continue
            value = float(match[1].replace(" ","").replace(",",""))
            unit = match[2].lower()
            expected = "kg" if parameter.endswith("mass") else "mm"
            if unit not in ({"kg","t"} if expected=="kg" else {"mm","m"}):
                continue
            yield {**meta,"parameter":parameter,"value":value*(1000 if unit in {"t","m"} else 1),"unit":expected,"document_location":f"page {page}: {line.strip()}","review_status":"pending"}
def main():
    manifest = ROOT / "documents.json"
    sources = {r["url"]:r for r in json.loads((ROOT/"sources.json").read_text())}
    records = []
    for meta in json.loads(manifest.read_text()) if manifest.exists() else []:
        source = sources.get(meta["source_url"],{})
        if source.get("permission_status") != "approved" or not source.get("permission_evidence"):
            continue
        path = (ROOT / "documents" / meta["file"]).resolve()
        if not path.is_relative_to((ROOT/"documents").resolve()):
            raise ValueError("Invalid document path")
        for i,page in enumerate(pages(path),1):
            records.extend(extract(page,i,{k:meta[k] for k in ("source_url","manufacturer","model","category","configuration")}))
    target = ROOT/"incoming"
    target.mkdir(exist_ok=True)
    (target/"extracted.json").write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"Extracted {len(records)} pending measurements")
if __name__ == "__main__":
    main()
