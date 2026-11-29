# DeroGold mainnet floor bootstrap

This repository deploys a DeroGold mainnet node from the verified history floor at block **2,700,000**. The normal path downloads a ready-to-run compact database. It does not rebuild 1.299 billion database rows on the user's machine.

The package contains public chain state only. It contains no wallet, seed, private key or user secret.

## Ready compact database

| | Value |
|---|---|
| History floor | `2,700,000` |
| Snapshot top | `2,999,561` |
| Snapshot top hash | `4e511b37af2e177c9a3f517e4a543c8f4be3323364f38de36a1c295319aafad1` |
| Download | 43,986,181,779 bytes in 41 chunks |
| Archive SHA-256 | `a98087f82d7e4a64f10db64d39fe300515312ed6a333ff9b0cbf4573b70a27c7` |
| Compatible core revision | `78a4708de8fc0feb989582942b08b009ed5424ae` |

The downloader uses GitHub Release assets first and `bootstrap.derogold.online` as a fallback. Every chunk and the concatenated archive are SHA-256 verified. Restore streams the verified chunks through zstd into a private staging directory, then atomically activates `node/`; it never creates a second 44 GB archive file.

## Container deployment

Requirements: Linux, Git, Docker, Python 3, curl, GNU tar and zstd. Allow **100 GB** during installation for the 43.99 GB download plus the extracted 45.99 GB node. Once the node works, the downloaded chunks can be deleted to reclaim 43.99 GB.

```bash
git clone https://github.com/derogold/derogold-floor-bootstrap.git
cd derogold-floor-bootstrap
./build-image.sh
./download-ready-db.py ./ready-db --jobs 4
./restore-ready-db.sh ./ready-db ./data
./run-node.sh ./data
```

Downloads resume safely. Re-running the downloader skips chunks whose size and SHA-256 already match. `restore-ready-db.sh` refuses an existing `./data/node`; it cannot overwrite an existing node database.

Keep any previous full node database until the compact node has synchronized and passed your own checks.

## Identity and acceptance

- floor anchor hash: `088438ac255023638252a926c0ff4177a90224a90453d5764902d1f844e3394c`
- compact state logical root: `84cce5cbedb29fce54a37a18402da45a0d396b8b1a198ce9dffe4f910bea5c17`
- ready archive manifest: [`ready-floor-db-h2999561-v1/ready-db-manifest.json`](ready-floor-db-h2999561-v1/ready-db-manifest.json)

A clean restore on Kobe opened the compact database, loaded 678,335,340 outputs and 620,750,520 key images, resumed at the recorded top, synchronized to the live network, and returned the same canonical block hash as two reference nodes at height 2,999,573.

## Source package and reproducibility

The original floor-state package remains available for builders and independent reproduction. It is **not** the normal deployment path: reconstructing the database from it is expensive.

- 61,296,590,852 compressed bytes
- 679 output chunks + 621 key-image chunks
- GitHub releases `floor-2700000-outputs-v1` and `floor-2700000-key-images-v1` (primary)
- `https://bootstrap.derogold.online/floor-2700000-v1/` (fallback)

`download.py` downloads and verifies that source package. `import-floor.sh` runs the builder/importer path. The importer verifies the manifest, every chunk, ordering, counts and logical root before activation. Full 1.299-billion-row readback is builder acceptance only and is not part of user deployment.

## Scope

A floor node validates and stores the chain from height 2,700,001 onward. It cannot serve raw block bodies from before the floor. Wallet restoration should start at height 2,700,000 or later.

If a wallet has balances received below the floor height, the owner can use a public full node to send those balances back to the same wallet, then sync the wallet from the height where that transaction was included. Alternatively, create a new wallet, send the balances to its address through a public full node, and sync the new wallet from the transaction height. A suitable public full node endpoint will be published separately.
