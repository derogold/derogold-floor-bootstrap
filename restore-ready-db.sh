#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 2 ]; then
  echo "usage: $0 DOWNLOADED_PARTS_DIRECTORY DATA_PARENT" >&2
  exit 2
fi

root=$(cd "$(dirname "$0")" && pwd)
version=ready-floor-db-h2999561-v1
parts=$(realpath "$1")
parent=$(realpath -m "$2")
destination="$parent/node"
staging="$parent/.node-ready-restore.$$"

command -v python3 >/dev/null
command -v zstd >/dev/null
command -v tar >/dev/null
mkdir -p "$parent"
chmod 700 "$parent"
[ ! -e "$destination" ] || { echo "refusing existing $destination" >&2; exit 1; }
[ ! -e "$staging" ] || { echo "refusing existing $staging" >&2; exit 1; }
mkdir -m 700 "$staging"
cleanup() { rm -rf -- "$staging"; }
trap cleanup EXIT HUP INT TERM

python3 "$root/stream-ready-db.py" \
  "$root/$version/ready-db-manifest.json" "$parts" \
  | zstd --decompress --stdout \
  | tar -xf - -C "$staging"

[ -d "$staging/DB" ] || { echo "restored archive has no DB directory" >&2; exit 1; }
[ -d "$staging/floor-state" ] || { echo "restored archive has no floor-state directory" >&2; exit 1; }
[ ! -e "$destination" ] || { echo "destination appeared during restore: $destination" >&2; exit 1; }
mv -T -- "$staging" "$destination"
sync -f "$parent" 2>/dev/null || true
trap - EXIT HUP INT TERM
printf 'PASS data_dir=%s archive_sha256=%s\n' \
  "$destination" \
  'a98087f82d7e4a64f10db64d39fe300515312ed6a333ff9b0cbf4573b70a27c7'
