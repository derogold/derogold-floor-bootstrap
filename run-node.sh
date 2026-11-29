#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -lt 1 ]; then echo "usage: $0 DATA_PARENT [daemon arguments...]" >&2; exit 2; fi
parent=$(realpath "$1"); shift
exec docker run --rm --name derogold-floor-node -p 127.0.0.1:7979:7979 -p 42079:42079 -v "$parent/node:/data" derogold-floor-node:2718de6a --data-dir /data --rpc-bind-ip 0.0.0.0 --rpc-bind-port 7979 "$@"
