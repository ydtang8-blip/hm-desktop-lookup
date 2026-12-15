#!/usr/bin/env python3
"""Ask Anthropic for the current Claude Desktop packages and write latest.json."""
import json
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit

ENDPOINTS = {
    "darwin/universal/dmg": "https://api.anthropic.com/api/desktop/darwin/universal/dmg/latest",
    "win32/x64/msix": "https://api.anthropic.com/api/desktop/win32/x64/msix/latest",
    "win32/arm64/msix": "https://api.anthropic.com/api/desktop/win32/arm64/msix/latest",
}


def fetch(url: str) -> dict:
    request = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": "HarbourMind"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def main() -> None:
    packages = {}
    versions = set()
    for path, endpoint in ENDPOINTS.items():
        body = fetch(endpoint)
        version = body["version"]
        source = body["url"]
        target = urlsplit(source)
        filename = target.path.rsplit("/", 1)[-1]
        prefix, extension = path.rsplit("/", 1)
        if (
            target.scheme != "https"
            or target.hostname != "downloads.claude.ai"
            or f"/releases/{prefix}/{version}/" not in target.path
            or not filename.endswith("." + extension)
            or "/" in filename
            or "/" in version
        ):
            raise SystemExit("latest lookup returned an unexpected package")
        packages[path] = source
        versions.add(version)
    if len(versions) != 1:
        raise SystemExit("latest lookup returned mixed versions")
    document = {"packages": packages, "version": versions.pop()}
    destination = Path(__file__).resolve().parents[1] / "latest.json"
    destination.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n")
    print(document["version"])


if __name__ == "__main__":
    main()
