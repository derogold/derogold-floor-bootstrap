#!/usr/bin/env python3
import argparse, concurrent.futures, hashlib, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent
VERSION = "floor-2700000-v1"
BOOTSTRAP = f"https://bootstrap.derogold.online/{VERSION}"
GITHUB = "https://github.com/derogold/derogold-floor-bootstrap/releases/download"

def sha256(path):
    h=hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda:f.read(8*1024*1024),b""): h.update(block)
    return h.hexdigest()

def load_chunks(section):
    p=ROOT/VERSION/section/"compressed-chunks.json"
    d=json.loads(p.read_text())
    return [(section, c["path"], c["compressed_hash"], c["compressed_bytes"]) for c in d["chunks"]]

def url_for(mirror, section, name):
    if mirror=="bootstrap": return f"{BOOTSTRAP}/{section}/{name}"
    tag="floor-2700000-outputs-v1" if section=="outputs" else "floor-2700000-key-images-v1"
    return f"{GITHUB}/{tag}/{name}"

def fetch_one(args):
    mirror,dest,item=args; section,name,want,size=item
    out=dest/section/name; out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists() and out.stat().st_size==size and sha256(out)==want: return (name,"ok")
    if out.exists() and out.stat().st_size>size: out.unlink()
    mirrors=("github","bootstrap") if mirror=="auto" else (mirror,)
    failures=[]
    for selected in mirrors:
        url=url_for(selected,section,name)
        for attempt in range(2):
            try:
                subprocess.run(["curl","--fail","--location","--retry","5","--retry-all-errors","--continue-at","-","--output",str(out),url],check=True)
                if out.stat().st_size==size and sha256(out)==want: return (name,f"downloaded:{selected}")
                failures.append(f"{selected}: checksum mismatch")
            except subprocess.CalledProcessError as e:
                failures.append(f"{selected}: curl exit {e.returncode}")
            out.unlink(missing_ok=True)
    raise RuntimeError(f"download failed: {name}: {'; '.join(failures)}")

def main():
    ap=argparse.ArgumentParser(description="Download and verify the DeroGold mainnet floor package")
    ap.add_argument("destination",type=pathlib.Path)
    ap.add_argument("--mirror",choices=("auto","bootstrap","github"),default="auto")
    ap.add_argument("--jobs",type=int,default=6)
    ns=ap.parse_args()
    if not 1<=ns.jobs<=32: ap.error("--jobs must be 1..32")
    dest=ns.destination.resolve(); dest.mkdir(parents=True,exist_ok=True)
    # Copy the small, Git-tracked identity files into the deployable package.
    source=ROOT/VERSION
    for rel in ["manifest.bin","assembly-receipt.json","trusted-inputs.json","outputs/compressed-chunks.json","key-images/compressed-chunks.json","consensus/consensus-000000.bin.zst"]:
        src=source/rel; out=dest/rel; out.parent.mkdir(parents=True,exist_ok=True); out.write_bytes(src.read_bytes())
    receipt=json.loads((dest/"assembly-receipt.json").read_text())
    if sha256(dest/"manifest.bin")!=receipt["manifest_sha256"]: raise SystemExit("manifest checksum mismatch")
    items=load_chunks("outputs")+load_chunks("key-images")
    done=0
    with concurrent.futures.ThreadPoolExecutor(max_workers=ns.jobs) as ex:
        futures={ex.submit(fetch_one,(ns.mirror,dest,item)):item for item in items}
        for f in concurrent.futures.as_completed(futures):
            f.result(); done+=1
            if done%25==0 or done==len(items): print(f"verified {done}/{len(items)} chunks",flush=True)
    print(f"PASS package={dest} chunks={len(items)} manifest_sha256={receipt['manifest_sha256']}")
if __name__=="__main__": main()
