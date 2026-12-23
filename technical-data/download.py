"""Local files and conditional HTTPS retrieval from approved origins."""
import hashlib
import json
from pathlib import Path
import urllib.request
from urllib.error import HTTPError
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
LIMIT = 20 * 1024 * 1024


def check(url, source):
    dest, origin = urlsplit(url), urlsplit(source)
    if (dest.scheme != "https" or origin.scheme != "https" or not dest.hostname
            or dest.username is not None or dest.hostname != origin.hostname
            or (dest.port or 443) != (origin.port or 443)):
        raise ValueError("Document outside approved origin")


class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        check(newurl, req.full_url)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, target, opener):
    cache = target.with_name(target.name + ".cache.json")
    headers = {"User-Agent": "NexusFleetCatalog/2.0"}
    if target.exists() and cache.exists():
        state = json.loads(cache.read_text())
        if state["url"] == url and state["digest"] == hashlib.sha256(target.read_bytes()).hexdigest():
            headers.update(state["headers"])
    try:
        response = opener.open(urllib.request.Request(url, headers=headers), timeout=45)
    except HTTPError as error:
        if error.code == 304 and len(headers) > 1:
            return
        raise
    with response:
        check(response.geturl(), url)
        data = response.read(LIMIT + 1)
        if not data or len(data) > LIMIT:
            raise ValueError("Invalid document size")
        validators = {k: response.headers[h] for k, h in
                      [("If-None-Match", "ETag"), ("If-Modified-Since", "Last-Modified")]
                      if response.headers.get(h)}
    temp = target.with_suffix(target.suffix + ".part")
    temp.write_bytes(data)
    temp.replace(target)
    cache.write_text(json.dumps(dict(url=url, digest=hashlib.sha256(data).hexdigest(), headers=validators)))


def main(root=ROOT):
    sources = {s["url"]: s for s in json.loads((root / "sources.json").read_text(encoding="utf-8"))}
    docs = (root / "documents").resolve()
    opener = urllib.request.build_opener(Redirect())
    seen = {}
    for entry in json.loads((root / "documents.json").read_text(encoding="utf-8")):
        source = sources.get(entry["source_url"], {})
        if source.get("permission_status") != "approved" or not (source.get("permission_evidence") or "").strip():
            continue
        target = (docs / entry["file"]).resolve()
        if not target.is_relative_to(docs) or target.suffix.lower() not in {".pdf", ".html", ".htm"}:
            raise ValueError("Invalid document destination")
        url = entry.get("document_url")
        if target in seen:
            if seen[target] != (source["url"], url):
                raise ValueError("Conflicting document paths")
            continue
        seen[target] = source["url"], url
        if url:
            check(url, source["url"])
            target.parent.mkdir(parents=True, exist_ok=True)
            fetch(url, target, opener)
        elif not target.is_file() or not 0 < target.stat().st_size <= LIMIT:
            raise ValueError(f"Missing or invalid local document: {target}")


if __name__ == "__main__":
    main()
