#!/usr/bin/env python3
"""Download the EasyGeSe collection (Zenodo record 15348871, CC-BY-4.0) into data/raw/ and verify checksums.

- md5 values are those published by Zenodo for the record; SHA-256 values are recorded in data/checksums.sha256
  on first download and verified on every later run.
- Usage: python scripts/get_data.py [--datasets wheatG rice pine ...] [--skip-large]
If Zenodo is unreachable: HUMAN BLOCKER — upload the files listed in data/README.md to data/raw/.
"""
import argparse, hashlib, json, sys, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
SHA = ROOT / "data" / "checksums.sha256"
RECORD = "15348871"
ALL = ["wheatG", "rice", "pine", "barley", "bean", "lentil", "maize", "soybean", "pig", "oyster"]
LARGE = {"maize", "barley"}

def digest(p, algo):
    h = hashlib.new(algo)
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--datasets", nargs="*", default=ALL); ap.add_argument("--skip-large", action="store_true")
    a = ap.parse_args()
    RAW.mkdir(parents=True, exist_ok=True)
    meta = json.load(urllib.request.urlopen(f"https://zenodo.org/api/records/{RECORD}", timeout=60))
    files = {f["key"]: f for f in meta["files"]}
    known = {}
    if SHA.exists():
        for line in SHA.read_text().splitlines():
            h, n = line.split()
            known[n] = h
    bad = 0
    for ds in a.datasets:
        if a.skip_large and ds in LARGE:
            print(f"skip {ds} (large)"); continue
        for suffix in "XYZ":
            key = f"{ds}{suffix}.csv" if suffix != "Z" else f"{ds}Z.json"
            f = files[key]; dest = RAW / key
            if not dest.exists() or dest.stat().st_size != f["size"]:
                print(f"downloading {key} ({f['size']/1e6:.1f} MB)", flush=True)
                urllib.request.urlretrieve(f"https://zenodo.org/records/{RECORD}/files/{key}?download=1", dest)
            md5 = digest(dest, "md5")
            if "md5:" + md5 != f["checksum"]:
                print(f"MD5 MISMATCH {key}"); bad += 1; continue
            sha = digest(dest, "sha256")
            if key in known and known[key] != sha:
                print(f"SHA256 MISMATCH {key}"); bad += 1; continue
            known[key] = sha
            print(f"ok {key}")
    SHA.write_text("".join(f"{h}  {n}\n" for n, h in sorted(known.items())))
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
