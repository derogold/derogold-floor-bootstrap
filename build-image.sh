#!/usr/bin/env bash
set -euo pipefail
core_ref=2718de6ac1d4e2b15355f661d83f1d866ecaaa68
work=${TMPDIR:-/tmp}/derogold-core-floor-${core_ref:0:8}
if [ ! -d "$work/.git" ]; then git clone https://github.com/derogold/derogold-core.git "$work"; fi
git -C "$work" fetch origin "$core_ref"
git -C "$work" checkout --detach "$core_ref"
docker build --target release_derogoldd -t derogold-floor-node:${core_ref:0:8} "$work"
docker run --rm --entrypoint sh derogold-floor-node:${core_ref:0:8} -c "test -x /usr/local/bin/DeroGoldd && test -x /usr/local/bin/snapshot-importer"
echo "PASS image=derogold-floor-node:${core_ref:0:8}"
