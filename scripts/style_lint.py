#!/usr/bin/env python3
"""I.2 style linter. Usage: python scripts/style_lint.py manuscript/source/*.md
Reports banned phrases, rationed words, em-dash density, sentence-length variance, repeated openers,
bullet lists in body, and Results/Discussion paragraphs without a number or citation. Exit 1 on any ERROR."""
import re, sys, statistics as st
from pathlib import Path

BANNED = [r"\bdelve", r"\btapestry", r"\brealm", r"\blandscape\b", r"\bintricate", r"\bmeticulous", r"\bpivotal", r"\bparamount",
          r"\bseamless", r"cutting-edge", r"groundbreaking", r"revolutionary", r"unprecedented", r"game-changer", r"harness the power",
          r"\bunlock", r"shed light on", r"pave the way", r"a testament to", r"plays? a (crucial|vital) role", r"in today's world",
          r"in the era of", r"it is worth noting", r"it is important to note", r"^\s*Notably,", r"\bleverag", r"In conclusion,"]
RATION = {r"\bnovel\b": 2, r"\brobust(ly|ness)?\b": 6, r"not only\b.*\bbut also": 1}
CHAIN = re.compile(r"\b(Moreover|Furthermore|Additionally)\b")


def sentences(t):
    t = re.sub(r"\(([^()]*)\)", " ", t)
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t) if len(s.split()) > 2]


def main(files):
    errors = warns = 0; allsent = []; counts = {k: 0 for k in RATION}; words = 0; emd = 0
    for fn in files:
        txt = Path(fn).read_text(); words += len(txt.split()); emd += txt.count("—")
        body = re.sub(r"^#.*$", "", txt, flags=re.M)
        for pat in BANNED:
            for m in re.finditer(pat, body, flags=re.I | re.M):
                print(f"ERROR {fn}: banned '{m.group(0)}'"); errors += 1
        for pat in RATION:
            counts[pat] += len(re.findall(pat, body, flags=re.I))
        for m in re.finditer(r"\?\s", body):
            ctx = body[max(0, m.start() - 60): m.start() + 1].replace("\n", " ")
            print(f"WARN {fn}: question mark (rhetorical question?) ...{ctx}"); warns += 1
        if re.search(r"^\s*[-*•] ", body, flags=re.M):
            print(f"ERROR {fn}: bullet list in body"); errors += 1
        if len(CHAIN.findall(body)) > 2:
            print(f"ERROR {fn}: {len(CHAIN.findall(body))} Moreover/Furthermore/Additionally"); errors += 1
        if re.search(r"significan", body, re.I):
            for m in re.finditer(r"[^.]*significan[^.]*\.", body, re.I):
                if not re.search(r"p\s*[<=≤]|Holm|Wilcoxon|test|statistic", m.group(0), re.I):
                    print(f"WARN {fn}: 'significant' without a test nearby: {m.group(0)[:120]}"); warns += 1
        sents = sentences(body); allsent += sents
        openers = [s.split()[0].lower() for s in sents]
        for i in range(2, len(openers)):
            if openers[i] == openers[i - 1] == openers[i - 2]:
                print(f"WARN {fn}: three consecutive sentences start with '{openers[i]}'"); warns += 1
        if any(k in fn for k in ("results", "discussion")):
            for para in [p for p in body.split("\n\n") if len(p.split()) > 40]:
                if not re.search(r"\d|\{\{|\([A-Z][a-z]+.*\d{4}\)", para):
                    print(f"WARN {fn}: paragraph without number or citation: {para[:90]}..."); warns += 1
    for pat, lim in RATION.items():
        if counts[pat] > lim:
            print(f"ERROR rationed '{pat}' used {counts[pat]} times (limit {lim})"); errors += 1
    pages = max(1, words / 500)
    if emd > pages:
        print(f"ERROR em-dashes {emd} > 1 per page ({pages:.0f} pages)"); errors += 1
    L = [len(s.split()) for s in allsent]
    if L:
        print(f"sentences={len(L)} mean_len={st.mean(L):.1f} sd_len={st.pstdev(L):.1f} words={words} em_dashes={emd} rationed={counts}")
        if st.pstdev(L) < 5:
            print("WARN low sentence-length variance"); warns += 1
    print(f"style_lint: {errors} errors, {warns} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
