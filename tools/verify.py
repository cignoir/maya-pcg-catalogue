"""Re-hash every embedded artifact and compare against catalogue.json.

``carton-maya catalogue lint`` checks that each zip exists and carries a
sha256; it does not re-read the bytes. For an embedded catalogue the
digest is the source of truth the installer verifies against, so a stale
one means every subscriber's install fails. This closes that gap and is
the CI gate alongside the linter.
"""

import hashlib
import json
import os
import sys

CATALOGUE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGUE_JSON = os.path.join(CATALOGUE_DIR, "catalogue.json")


def sha256_of(path):
    digest = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main():
    with open(CATALOGUE_JSON, "r", encoding="utf-8") as f:
        catalogue = json.load(f)

    failures = []
    checked = 0
    for pkg_id, pkg in sorted((catalogue.get("packages") or {}).items()):
        origin = pkg.get("origin") or {}
        if origin.get("type") != "embedded":
            continue
        for version, info in sorted((origin.get("versions") or {}).items()):
            url = info.get("download_url", "")
            if url.startswith(("http://", "https://")):
                continue
            path = os.path.join(CATALOGUE_DIR, url)
            label = "{} v{}".format(pkg_id, version)
            if not os.path.isfile(path):
                failures.append("{}: missing {}".format(label, url))
                continue
            checked += 1
            actual_size = os.path.getsize(path)
            if info.get("size_bytes") != actual_size:
                failures.append("{}: size_bytes {} != {}".format(
                    label, info.get("size_bytes"), actual_size))
            actual_sha = sha256_of(path)
            if info.get("sha256") != actual_sha:
                failures.append("{}: sha256 mismatch (file is {})".format(
                    label, actual_sha))

    for failure in failures:
        print("ERROR {}".format(failure), file=sys.stderr)
    if failures:
        return 1
    print("{} artifact(s) verified.".format(checked))
    return 0


if __name__ == "__main__":
    sys.exit(main())
