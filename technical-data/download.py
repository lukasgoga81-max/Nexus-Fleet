import json
import urllib.request
from urllib.parse import urlsplit
from pathlib import Path
ROOT = Path(__file__).resolve().parent
LIMIT = 20 * 1024 * 1024

def main():
    sources = {s["url"]:s for s in json.loads((ROOT/"sources.json").read_text())}
    docs = ROOT/"documents"
    docs.mkdir(exist_ok=True)
    for entry in json.loads((ROOT/"documents.json").read_text()):
        source = sources.get(entry["source_url"],{})
        if source.get("permission_status") != "approved" or not source.get("permission_evidence"):
            continue
        url = entry["document_url"]
        if urlsplit(url).scheme != "https" or urlsplit(url).hostname != urlsplit(entry["source_url"]).hostname:
            raise ValueError("Document host must match approved source")
        target = (docs/entry["file"]).resolve()
        if not target.is_relative_to(docs.resolve()) or target.suffix.lower() not in {".pdf",".html",".htm"}:
            raise ValueError("Invalid document destination")
        request = urllib.request.Request(url,headers={"User-Agent":"NexusFleetCatalog/0.1"})
        with urllib.request.urlopen(request,timeout=45) as response:
            if urlsplit(response.geturl()).hostname != urlsplit(url).hostname or urlsplit(response.geturl()).scheme != "https":
                raise ValueError("Unexpected redirect")
            data = response.read(LIMIT+1)
        if len(data)>LIMIT:
            raise ValueError("Document exceeds size limit")
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
if __name__ == "__main__":
    main()
