#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 2 ]; then echo "usage: $0 PACKAGE_DIRECTORY DATA_PARENT" >&2; exit 2; fi
package=$(realpath "$1"); parent=$(realpath -m "$2")
mkdir -p "$parent"; chmod 700 "$parent"
[ ! -e "$parent/node" ] || { echo "refusing existing $parent/node" >&2; exit 1; }
image=derogold-floor-node:2718de6a
docker run --rm --user "$(id -u):$(id -g)" --entrypoint /usr/local/bin/snapshot-importer -v "$package:/package:ro" -v "$parent:/data" "$image" /package /data staging node
printf "PASS data_dir=%s/node\n" "$parent"
