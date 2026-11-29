#!/usr/bin/env bash
set -euo pipefail
core_ref=78a4708de8fc0feb989582942b08b009ed5424ae
work=${TMPDIR:-/tmp}/derogold-core-floor-${core_ref:0:8}
if [ ! -d "$work/.git" ]; then
  rm -rf "$work"
  mkdir -p "$work"
  git -C "$work" init
  git -C "$work" remote add origin https://github.com/derogold/derogold-core.git
fi
git -C "$work" fetch --depth 1 origin "$core_ref"
git -C "$work" checkout --detach FETCH_HEAD
docker build --target release_derogoldd -t derogold-floor-node:${core_ref:0:8} "$work"
docker run --rm --entrypoint sh derogold-floor-node:${core_ref:0:8} -c "test -x /usr/local/bin/DeroGoldd && test -x /usr/local/bin/snapshot-importer"
echo "PASS image=derogold-floor-node:${core_ref:0:8}"
