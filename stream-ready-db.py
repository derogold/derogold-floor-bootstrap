#!/usr/bin/env python3
"""Verify ready-DB chunks while streaming their concatenated archive to stdout."""

import argparse
import hashlib
import json
import pathlib
import sys


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=pathlib.Path)
    parser.add_argument("parts", type=pathlib.Path)
    args = parser.parse_args()
    manifest = json.loads(args.manifest.read_text())
    archive_hash = hashlib.sha256()
    archive_bytes = 0

    for index, item in enumerate(manifest["chunks"], 1):
        path = args.parts / item["name"]
        if not path.is_file() or path.stat().st_size != item["bytes"]:
            raise SystemExit(f"missing or wrong-sized chunk: {path}")
        chunk_hash = hashlib.sha256()
        chunk_bytes = 0
        with path.open("rb") as handle:
            for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
                chunk_hash.update(block)
                archive_hash.update(block)
                chunk_bytes += len(block)
                archive_bytes += len(block)
                sys.stdout.buffer.write(block)
        if chunk_bytes != item["bytes"] or chunk_hash.hexdigest() != item["sha256"]:
            raise SystemExit(f"checksum failure: {path}")
        print(f"verified stream chunk {index}/{len(manifest['chunks'])}", file=sys.stderr)

    if archive_bytes != manifest["archive"]["bytes"]:
        raise SystemExit("concatenated archive size mismatch")
    if archive_hash.hexdigest() != manifest["archive"]["sha256"]:
        raise SystemExit("concatenated archive SHA-256 mismatch")
    print(
        f"PASS archive_bytes={archive_bytes} archive_sha256={archive_hash.hexdigest()}",
        file=sys.stderr,
    )


if __name__ == "__main__":
    try:
        main()
    except BrokenPipeError:
        raise SystemExit(1)
