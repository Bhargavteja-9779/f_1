import sys, docx
from docx.shared import Pt, Cm
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
for f in sys.argv[1:]:
    d=docx.Document(f)
    for s in d.sections:
        s.page_width=Cm(21); s.page_height=Cm(29.7)
        s.left_margin=s.right_margin=Cm(2); s.top_margin=s.bottom_margin=Cm(2.2)
    for t in d.tables:
        tblPr=t._tbl.tblPr
        for el in tblPr.findall(qn('w:tblW')): tblPr.remove(el)
        w=OxmlElement('w:tblW'); w.set(qn('w:w'),'5000'); w.set(qn('w:type'),'pct'); tblPr.append(w)
        lay=OxmlElement('w:tblLayout'); lay.set(qn('w:type'),'autofit'); tblPr.append(lay)
        b=OxmlElement('w:tblBorders')
        for e in ('top','bottom','insideH'):
            x=OxmlElement(f'w:{e}'); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'4'); x.set(qn('w:color'),'999999'); b.append(x)
        tblPr.append(b)
        n=len(t.columns); fs=Pt(7) if n>=8 else Pt(8)
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(0)
                    for r in p.runs: r.font.size=fs
    d.save(f)

# pass 2: explicit content-based column widths
for f in sys.argv[1:]:
    d=docx.Document(f)
    for t in d.tables:
        n=len(t.columns); W=17.0
        need=[]
        for j in range(n):
            txt=[t.rows[i].cells[j].text for i in range(len(t.rows))]
            longword=max((len(w) for s in txt for w in s.split()), default=1)
            longcell=max((len(s) for s in txt), default=1)
            need.append(max(longword+1, 4.5, min(longcell, 28)*0.6))
        tot=sum(need); ws=[W*x/tot for x in need]
        tblPr=t._tbl.tblPr
        for el in tblPr.findall(qn('w:tblLayout')): el.set(qn('w:type'),'fixed')
        grid=t._tbl.tblGrid
        for j,gc in enumerate(grid.findall(qn('w:gridCol'))): gc.set(qn('w:w'),str(int(ws[j]/2.54*1440)))
        for row in t.rows:
            for j,c in enumerate(row.cells): c.width=Cm(ws[j])
    d.save(f)
