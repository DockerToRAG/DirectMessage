# -*- coding: utf-8 -*-
"""독립 측정 2 — 글자 수 정의를 나눠 센다 (w:t 만 / tab·br 포함)."""
import sys, xml.etree.ElementTree as ET, zipfile
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def texts(p, with_marks):
    out = []
    for node in p.iter():
        if node.tag == W + "t":
            out.append(node.text or "")
        elif with_marks and node.tag == W + "tab":
            out.append("\t")
        elif with_marks and node.tag == W + "br":
            out.append("\n")
    return "".join(out)

tot_t = tot_m = tot_p = 0
for path in sys.argv[1:]:
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    print("== %s" % path.split("/")[-1][:12])
    for tbl in root.iter(W + "tbl"):
        for rno, tr in enumerate(tbl.findall(W + "tr")):
            pr = tr.find(W + "trPr")
            if pr is None or pr.find(W + "gridBefore") is None:
                continue
            tcs = tr.findall(W + "tc")
            if len(tcs) != 1:
                continue
            for p in tcs[0].findall(W + "p"):
                a, b = texts(p, False), texts(p, True)
                if not b.strip():
                    continue
                tot_p += 1
                tot_t += len(a)
                tot_m += len(b)
                print("   row=%-3d w:t만=%-4d tab포함=%-4d %r"
                      % (rno, len(a), len(b), a[:60]))
print()
print("문단 %d · w:t 만 %d자 · tab·br 포함 %d자" % (tot_p, tot_t, tot_m))
