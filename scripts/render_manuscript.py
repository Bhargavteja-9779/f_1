#!/usr/bin/env python3
"""Fill {{key}} placeholders in manuscript/source/*.md from results/manuscript_numbers.json (scripts/manuscript_numbers.py).
Writes manuscript/build/<same name>.md. Fails (exit 1) on any unknown key, so no number can be typed by hand silently."""
import json, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
PAT = re.compile(r"\{\{\s*([^}]+?)\s*\}\}")

def main():
    N = json.loads((ROOT / "results" / "manuscript_numbers.json").read_text())
    out = ROOT / "manuscript" / "build"; out.mkdir(parents=True, exist_ok=True)
    missing = []
    for src in sorted((ROOT / "manuscript" / "source").glob("*.md")):
        txt = src.read_text()
        def sub(m):
            k = m.group(1)
            if k not in N:
                missing.append(f"{src.name}: {k}"); return m.group(0)
            return N[k]
        (out / src.name).write_text(PAT.sub(sub, txt))
    if missing:
        print("UNKNOWN PLACEHOLDERS:\n" + "\n".join(missing)); return 1
    print(f"rendered {len(list((ROOT / 'manuscript' / 'source').glob('*.md')))} files -> manuscript/build/")
    return 0

if __name__ == "__main__":
    sys.exit(main())
