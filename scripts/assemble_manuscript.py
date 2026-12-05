#!/usr/bin/env python3
"""Assemble manuscript/build/Manuscript.md in Frontiers order from the rendered parts in manuscript/build/
(run scripts/render_manuscript.py first). Word count = Introduction..Discussion body text (headings, captions,
tables, references and back matter excluded), as the journal counts it."""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "manuscript" / "build"
TABLES = ["Table1_datasets", "Table2_main", "Table3_paired", "Table4_by_dataset"]


def body_words(md):
    txt = "\n".join(l for l in md.splitlines() if not l.startswith("#"))
    return len(re.findall(r"\S+", txt))


def split_sections(md):
    """{level-1 heading: text}"""
    out, cur = {}, None
    for line in md.splitlines():
        if line.startswith("# "):
            cur = line[2:].strip(); out[cur] = []
        elif cur is not None:
            out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}


def main():
    head = (B / "00_abstract.md").read_text().splitlines()
    title = head[0].lstrip("# ").strip()
    running = next((l.split(":", 1)[1].strip() for l in head if l.lower().startswith("running title")), "")
    abstract = split_sections((B / "00_abstract.md").read_text()).get("Abstract", "")
    body = [(B / f).read_text().strip() for f in ("01_introduction.md", "02_methods.md", "03_results.md", "04_discussion.md")]
    back = split_sections((B / "07_backmatter.md").read_text())
    keywords = back.pop("Keywords", "")
    figs = (B / "05_figure_captions.md").read_text().split("\n", 1)[1].strip()
    figs_n = len(re.findall(r"^\*\*Figure \d+\.\*\*", figs, re.M))
    words = sum(body_words(x) for x in body)
    tables = [(ROOT / "tables" / "release" / f"{t}.md").read_text().strip() for t in TABLES if (ROOT / "tables" / "release" / f"{t}.md").exists()]
    refs = (B / "06_references.md").read_text().split("\n", 1)[1].strip()
    out = [f"# {title}", "", f"Running title: {running}", "",
           "P N Bhargav Teja¹ and Ragavan K¹*", "",
           "¹ School of Computer Science and Engineering (SCOPE), Vellore Institute of Technology, Vellore, Tamil Nadu 632014, India", "",
           "\\* Correspondence: Ragavan K, ragavan.k@vit.ac.in", "",
           "E-mail addresses: P N Bhargav Teja, bhargavteja.pn2023@vitstudent.ac.in; Ragavan K, ragavan.k@vit.ac.in", "",
           f"Word count (Introduction to Discussion): {words}. Figures: {figs_n}. Tables: {len(tables)}.", "",
           "## Abstract", "", abstract, "", "## Keywords", "", keywords, ""]
    for x in body:
        out += [re.sub(r"^(#+) ", lambda m: "#" * (len(m.group(1)) + 1) + " ", x, flags=re.M), ""]   # demote one level
    for k in ("Data availability statement", "Ethics statement", "Author contributions", "Funding", "Conflict of interest",
              "Generative AI statement", "Acknowledgements"):
        if k in back:
            out += [f"## {k}", "", back[k], ""]
    out += ["## Supplementary material", "",
            "The Supplementary Material for this article (Supplementary Methods S1–S3, Supplementary Results S1 and S3 and Supplementary Tables S1–S21 and Supplementary Figure S1) is provided as a separate file.", ""]
    out += ["## References", "", refs, "", "## Figure captions", "", figs, "", "## Tables", ""]
    for t in tables:
        out += [t, ""]
    (B / "Manuscript.md").write_text("\n".join(out) + "\n")
    print(f"manuscript/build/Manuscript.md: {words} words, {figs_n} figures, {len(tables)} tables")


if __name__ == "__main__":
    main()
