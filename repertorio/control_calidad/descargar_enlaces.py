"""Guarda respuestas públicas para el registro verificable de enlaces."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
from urllib.parse import urldefrag, urlsplit

from enlaces import collect


def request(url, cache, update):
    key = hashlib.sha256(url.encode()).hexdigest()
    metadata_path = cache / f"{key}.json"
    body_path = cache / f"{key}.body"
    if metadata_path.exists() and body_path.exists() and not update:
        stored = json.loads(metadata_path.read_text(encoding="utf-8"))
        if stored["status"] in {200, 404, 410}:
            return

    accept_xml = ["-H", "Accept: application/xml"] if "/datosabiertos/api/" in url else []
    temporary_body = body_path.with_suffix(".body.tmp")
    response = subprocess.run(
        [
            "curl", "-sSL", "--proto", "=http,https", "--proto-redir", "=http,https",
            "--max-time", "25", "--retry", "1", "--retry-max-time", "30",
            "-A", "Control de calidad de referencias normativas (documentos públicos)",
            *accept_xml, "-o", str(temporary_body),
            "-w", "%{http_code}\t%{url_effective}\t%{content_type}", url,
        ],
        capture_output=True, text=True, check=False,
    )
    status, actual_url, content_type = (response.stdout.strip("\n").split("\t", 2) + ["", "", ""])[:3]
    metadata = {
        "url": url,
        "status": int(status or "0"),
        "effective": actual_url,
        "type": content_type,
        "error": response.stderr.strip(),
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if temporary_body.exists():
        temporary_body.replace(body_path)
    else:
        body_path.unlink(missing_ok=True)
    metadata_path.write_text(json.dumps(metadata, ensure_ascii=False), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=Path("/tmp/qc-fetch"))
    parser.add_argument("--lista", type=Path, help="fichero de URLs, una por línea")
    parser.add_argument("--actualizar", action="store_true", help="repetir también consultas HTTP ya registradas")
    args = parser.parse_args()
    args.cache.mkdir(parents=True, exist_ok=True)
    refs = args.lista.read_text(encoding="utf-8").splitlines() if args.lista else collect()[0]
    urls = list(dict.fromkeys(urldefrag(s.strip())[0] for s in refs if urlsplit(s.strip()).scheme in {"http", "https"}))
    with ThreadPoolExecutor(max_workers=8) as pool:
        for index, _ in enumerate(pool.map(lambda url: request(url, args.cache, args.actualizar), urls), 1):
            if index % 100 == 0:
                print(f"{index}/{len(urls)} páginas procesadas", flush=True)
    print(f"{len(urls)} páginas procesadas", flush=True)


if __name__ == "__main__":
    main()
