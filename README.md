# DeroGold mainnet floor bootstrap

This repository deploys a DeroGold mainnet node from the verified history floor at block **2,700,000**. It carries public chain state only: output keys, spent key images and the bounded consensus windows required to validate block 2,700,001 onward. It contains no wallet, seed, private key or user secret.

## Identity

- floor height: `2,700,000`
- anchor hash: `088438ac255023638252a926c0ff4177a90224a90453d5764902d1f844e3394c`
- logical state root: `84cce5cbedb29fce54a37a18402da45a0d396b8b1a198ce9dffe4f910bea5c17`
- compressed package: 61,296,590,852 bytes in 1,306 files
- compatible core revision: `78a4708de8fc0feb989582942b08b009ed5424ae`

The 1,300 large data chunks are mirrored in two places:

- GitHub Releases `floor-2700000-outputs-v1` and `floor-2700000-key-images-v1` (primary)
- `https://bootstrap.derogold.online/floor-2700000-v1/` (fallback)

Each chunk is independently SHA-256 verified. The importer then verifies the binary manifest, every chunk, global ordering, record counts, logical root and database readback before atomically activating the new data directory.

## Container deployment

Requirements: Linux, Git, Docker, Python 3 and curl. Allow roughly 62 GB for the download and additional space for the imported database and post-floor chain.

```bash
git clone https://github.com/derogold/derogold-floor-bootstrap.git
cd derogold-floor-bootstrap
./build-image.sh
./download.py ./package --mirror bootstrap --jobs 6
./import-floor.sh ./package ./data
./run-node.sh ./data
```

Use `--mirror github` to download the same verified chunks from GitHub Releases. Downloads resume safely. Re-running the downloader skips chunks whose size and SHA-256 already match.

The importer refuses an existing destination. Keep any existing full node database untouched until the compact node has synchronized and passed your own checks.

## Files

`floor-2700000-v1/` contains the immutable manifest, trusted network identity, assembly receipt, per-section chunk indexes and the small consensus-window chunk. The large chunks do not belong in Git; they are release assets and direct-download objects.

## Scope

A floor node validates and stores the chain from height 2,700,001 onward. It cannot serve raw block bodies from before the floor. Wallet restoration should start at height 2,700,000 or later.

If a wallet has balances received below the floor height, the owner can use a public full node to send those balances back to the same wallet, then sync the wallet from the height where that transaction was included. Alternatively, create a new wallet, send the balances to its address through a public full node, and sync the new wallet from the transaction height. A suitable public full node endpoint will be published separately.
