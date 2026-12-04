# -*- coding: utf-8 -*-
"""독립 전수 조사 — stdlib 만. `gridBefore` 가 있고 셀이 하나이며 글자가
있는 표 행이 **어느 문서에 몇 개** 있는가. 제품 코드를 import 하지 않는다."""
import sys, xml.etree.ElementTree as ET, zipfile, os
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

def ptext(p):
    return "".join(n.text or "" for n in p.iter() if n.tag == W + "t")

docs = 0
bad = 0
hits = {}
for path in sys.argv[1:]:
    try:
        with zipfile.ZipFile(path) as zf:
            root = ET.fromstring(zf.read("word/document.xml"))
    except Exception:
        bad += 1
        continue
    docs += 1
    rows = chars = paras = 0
    for tbl in root.iter(W + "tbl"):
        for tr in tbl.findall(W + "tr"):
            pr = tr.find(W + "trPr")
            if pr is None or pr.find(W + "gridBefore") is None:
                continue
            tcs = tr.findall(W + "tc")
            if len(tcs) != 1:
                continue
            texts = [ptext(p) for p in tcs[0].findall(W + "p")]
            live = [t for t in texts if t.strip()]
            if not live:
                continue
            rows += 1
            paras += len(live)
            chars += sum(len(t) for t in live)
    if rows:
        hits[os.path.basename(path)] = (rows, paras, chars)
print("읽은 문서 %d · 실패 %d" % (docs, bad))
print("gridBefore + 단일셀 + 글자 있는 행을 가진 문서 %d" % len(hits))
for name in sorted(hits):
    print("   %-40s 행 %-3d 문단 %-3d 글자 %d" % ((name[:40],) + hits[name]))
