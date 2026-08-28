"""Publish a tool repository into this catalogue.

Usage::

    python tools/publish.py ../maya-roof-gen [../maya-lotus-gen ...]

Each argument is a Carton package folder (a directory holding
``package.json`` next to the importable module). The tool's committed
tree is exported with ``git archive`` and handed to Carton's own
publisher, so the zip, its injected ``package.json``, and the
``catalogue.json`` entry (sha256 / size_bytes / released_at) are exactly
what a publish from the Carton UI would produce.

Pass ``--dirty`` to publish the working tree instead of HEAD — useful
when trying something out locally, never for a version that ships.

Requires ``pip install carton-maya``.
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

from carton.core.config import CatalogueEntry, Config
from carton.core.publisher import Publisher, VersionConflictError
from carton.core.uuid_id import read_uuid

CATALOGUE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGUE_JSON = os.path.join(CATALOGUE_DIR, "catalogue.json")
RAW_URL = (
    "https://raw.githubusercontent.com/cignoir/maya-pcg-catalogue"
    "/main/catalogue.json"
)


def export_head(repo, dest):
    """Export ``repo``'s committed tree (HEAD) into ``dest``."""
    archive = os.path.join(dest, "_head.zip")
    os.makedirs(dest, exist_ok=True)
    subprocess.run(
        ["git", "-C", repo, "archive", "--format=zip", "-o", archive, "HEAD"],
        check=True,
    )
    with zipfile.ZipFile(archive) as zf:
        zf.extractall(dest)
    os.remove(archive)
    return dest


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repos", nargs="+", help="Paths to package folders")
    parser.add_argument(
        "--dirty", action="store_true",
        help="Publish the working tree instead of HEAD (local trials only)",
    )
    args = parser.parse_args(argv)

    with open(CATALOGUE_JSON, "r", encoding="utf-8") as f:
        catalogue = json.load(f)
    entry = CatalogueEntry(
        path=CATALOGUE_JSON,
        catalogue_id=read_uuid(catalogue, "catalogue_id"),
        display_name=catalogue.get("display_name", ""),
    )
    home_origin = {
        "type": "embedded",
        "catalogue_name": entry.display_name,
        "catalogue_id": entry.catalogue_id,
        "hint": RAW_URL,
    }

    staging = tempfile.mkdtemp(prefix="carton-catalogue-")
    config = Config(install_dir=staging, catalogues=[entry])
    publisher = Publisher(config)
    try:
        for repo in args.repos:
            repo = os.path.abspath(repo)
            if args.dirty:
                source = repo
            else:
                source = export_head(
                    repo, os.path.join(staging, "src", os.path.basename(repo)),
                )

            # Read the manifest out of what is actually being packed, not
            # out of the working tree: an uncommitted version bump would
            # otherwise ship HEAD's code under the new version number.
            with open(os.path.join(source, "package.json"), "r", encoding="utf-8") as f:
                meta = json.load(f)

            pkg_data = {
                "namespace": meta["namespace"],
                "name": meta["name"],
                "display_name": meta["display_name"],
                "version": meta["version"],
                "type": meta.get("type", "python_package"),
                "description": meta.get("description", ""),
                "author": meta.get("author", ""),
                "icon": meta.get("icon", ""),
                "entry_point": meta.get("entry_point", {}),
                "tags": meta.get("tags", []),
                "maya_versions": meta.get("maya_versions", []),
                "local_path": source,
                "is_folder": True,
                # Public catalogue: never leak the publisher's paths.
                "home_origin": home_origin,
            }
            try:
                result = publisher.publish(
                    pkg_data, entry, embed_source_path=False,
                )
            except VersionConflictError:
                print(
                    "{} v{} is already published - bump the version in "
                    "{}/package.json and commit it first.".format(
                        meta["name"], meta["version"], repo,
                    ),
                    file=sys.stderr,
                )
                return 1
            print("published {id} v{version}".format(**result))
            for warning in result.get("warnings", []):
                print("  warning: {}".format(warning))
    finally:
        shutil.rmtree(staging, ignore_errors=True)

    print("")
    print("Now run: python tools/verify.py && "
          "carton-maya catalogue lint catalogue.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
