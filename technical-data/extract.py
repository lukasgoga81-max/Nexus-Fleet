"""Extract review candidates from authorized local documents; never auto-verify."""
import hashlib
import json
from units import normalize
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
PROFILES = {
    "Caterpillar": {"shipping weight": "transport_mass", "shipping height": "transport_height"},
    "Volvo CE": {"overall transport length": "transport_length", "machine transport width": "transport_width"},
    "Liebherr": {"transportgewicht": "transport_mass", "transportbreite": "transport_width",
                 "transporthöhe": "transport_height", "transportlänge": "transport_length",
                 "einsatzgewicht": "operating_mass"},
}
PATTERNS["rated_lashing_force"] = "rated lashing force"


class HTMLText(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
    def handle_data(self, data):
        self.parts.append(data.strip())
    def handle_starttag(self, tag, attrs):
        if tag in {"td", "th"}:
            self.parts.append("|")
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
    labels = [(v, k) for k, v in PATTERNS.items()]
    labels.extend(PROFILES.get(meta.get("manufacturer"), {}).items())
    columns = meta.get("columns")
    for line in text.splitlines():
        cells = [" ".join(c.split()) for c in line.strip().lstrip("|").split("|")]
        if columns:
            if len(cells) != len(columns) + 1:
                continue
            candidates = [(cells[0] + " " + cell, col) for cell, col in zip(cells[1:], columns)]
        else:
            candidates = [(" ".join(cells), {})]
        for candidate, column in candidates:
            for label, parameter in labels:
                match = re.fullmatch(label + r"\s*[:=]?\s*([0-9][0-9., ]*)\s*(kg|t|mm|cm|m|daN|kN|N)", candidate, re.I)
                if not match:
                    continue
                try:
                    value, unit = normalize(parameter, match[1], match[2], meta.get("decimal", "."))
                except ValueError:
                    continue
                yield {**meta, **column, "decimal": ".", "parameter": parameter, "value": value,
                       "unit": unit, "document_location": f"page {page}: {candidate}",
                       "review_status": "pending"}


def main(root=ROOT):
    manifest = root / "documents.json"
    sources = {r["url"]:r for r in json.loads((root/"sources.json").read_text())}
    records = []
    for meta in json.loads(manifest.read_text()) if manifest.exists() else []:
        source = sources.get(meta["source_url"],{})
        if source.get("permission_status") != "approved" or not source.get("permission_evidence"):
            continue
        path = (root / "documents" / meta["file"]).resolve()
        if not path.is_relative_to((root/"documents").resolve()):
            raise ValueError("Invalid document path")
        info = dict(meta)
        info["digest"] = hashlib.sha256(path.read_bytes()).hexdigest()
        for col in info.get("columns", []):
            if set(col) - {"model", "configuration", "variant"} or not col.get("configuration"):
                raise ValueError("Invalid column mapping")
        for i,page in enumerate(pages(path),1):
            records.extend(extract(page,i,info))
    target = root/"incoming"
    target.mkdir(exist_ok=True)
    (target/"extracted.json").write_text(json.dumps(records,indent=2,ensure_ascii=False),encoding="utf-8")
    print(f"Extracted {len(records)} pending measurements")
if __name__ == "__main__":
    main()
