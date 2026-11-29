#!/usr/bin/env python3
"""Download and verify the ready-to-run DeroGold compact database."""

import argparse
import concurrent.futures
import hashlib
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent
VERSION = "ready-floor-db-h2999561-v1"
TAG = VERSION
BOOTSTRAP = f"https://bootstrap.derogold.online/{VERSION}"
GITHUB = f"https://github.com/derogold/derogold-floor-bootstrap/releases/download/{TAG}"


def sha256(path: pathlib.Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def valid(path: pathlib.Path, item: dict) -> bool:
    return (
        path.is_file()
        and path.stat().st_size == item["bytes"]
        and sha256(path) == item["sha256"]
    )


def url_for(mirror: str, name: str) -> str:
    base = GITHUB if mirror == "github" else BOOTSTRAP
    return f"{base}/{name}"


def fetch_one(mirror: str, destination: pathlib.Path, item: dict):
    output = destination / item["name"]
    partial = destination / f"{item['name']}.partial"
    if valid(output, item):
        return item["name"], "ok"
    output.unlink(missing_ok=True)
    mirrors = ("github", "bootstrap") if mirror == "auto" else (mirror,)
    failures = []
    for selected in mirrors:
        for attempt in range(2):
            command = [
                "curl",
                "--fail",
                "--location",
                "--retry",
                "5",
                "--retry-all-errors",
                "--continue-at",
                "-",
                "--output",
                str(partial),
                url_for(selected, item["name"]),
            ]
            result = subprocess.run(command)
            if result.returncode == 0 and valid(partial, item):
                partial.replace(output)
                return item["name"], f"downloaded:{selected}"
            failures.append(f"{selected} attempt {attempt + 1}: curl/checksum failure")
            if partial.exists() and partial.stat().st_size > item["bytes"]:
                partial.unlink()
        partial.unlink(missing_ok=True)
    raise RuntimeError(f"download failed for {item['name']}: {'; '.join(failures)}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download and SHA-256 verify the ready DeroGold compact database"
    )
    parser.add_argument("destination", type=pathlib.Path)
    parser.add_argument(
        "--mirror", choices=("auto", "github", "bootstrap"), default="auto"
    )
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    if not 1 <= args.jobs <= 16:
        parser.error("--jobs must be 1..16")

    manifest_path = ROOT / VERSION / "ready-db-manifest.json"
    manifest = json.loads(manifest_path.read_text())
    destination = args.destination.resolve()
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "ready-db-manifest.json").write_bytes(manifest_path.read_bytes())

    done = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as executor:
        futures = {
            executor.submit(fetch_one, args.mirror, destination, item): item
            for item in manifest["chunks"]
        }
        for future in concurrent.futures.as_completed(futures):
            name, source = future.result()
            done += 1
            print(f"verified {done}/{len(futures)} {name} {source}", flush=True)

    print(
        "PASS "
        f"chunks={len(manifest['chunks'])} "
        f"archive_bytes={manifest['archive']['bytes']} "
        f"archive_sha256={manifest['archive']['sha256']}"
    )


if __name__ == "__main__":
    main()
