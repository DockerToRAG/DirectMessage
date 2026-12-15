# -*- coding: utf-8 -*-
"""글자 없는 번호 문단의 갈래 — 문단표 숨김 · 표 안 · 그림 · 구역 나눔 … (원문만 · 제품 import 없음)."""
import sys, zipfile, collections, os
import xml.etree.ElementTree as ET
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
def val(n):
    return None if n is None else n.get(W + "val")
def on(node):
    return node is not None and node.get(W + "val") not in ("0", "false", "off")
total = collections.Counter(); perdoc = {}
for path in sys.argv[1:]:
    try:
        z = zipfile.ZipFile(path)
        doc = ET.fromstring(z.read("word/document.xml"))
        sty = ET.fromstring(z.read("word/styles.xml")) if "word/styles.xml" in z.namelist() else None
    except Exception:
        continue
    styles = {}
    default_p = None
    if sty is not None:
        for s in sty.findall(W + "style"):
            if s.get(W + "type") != "paragraph":
                continue
            ppr = s.find(W + "pPr"); rpr = s.find(W + "rPr")
            np_ = None if ppr is None else ppr.find(W + "numPr")
            styles[s.get(W + "styleId")] = (val(s.find(W + "basedOn")),
                                           None if np_ is None else (val(np_.find(W + "numId")), val(np_.find(W + "ilvl"))),
                                           rpr is not None and on(rpr.find(W + "vanish")))
            if s.get(W + "default") == "1":
                default_p = s.get(W + "styleId")
    parent = {c: p for p in doc.iter() for c in p}
    here = collections.Counter()
    for p in doc.iter(W + "p"):
        ppr = p.find(W + "pPr")
        np_ = None if ppr is None else ppr.find(W + "numPr")
        ps = (val(ppr.find(W + "pStyle")) if ppr is not None else None) or default_p
        num_id = None; src = ""
        if np_ is not None:
            num_id = val(np_.find(W + "numId")); src = "직접"
        if np_ is None or (num_id is None):
            s = ps; seen = 0
            while s in styles and seen < 12:
                if styles[s][1] is not None and styles[s][1][0] is not None:
                    num_id = styles[s][1][0]; src = "스타일"; break
                s = styles[s][0]; seen += 1
        if num_id in (None, "", "0"):
            continue
        text = "".join(t.text or "" for t in p.iter(W + "t"))
        if text.strip():
            continue
        if any(True for _ in p.iter(W + "drawing")) or any(True for _ in p.iter(W + "pict")) or any(True for _ in p.iter("{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath")):
            kind = "그림 · 수식 있음"
        else:
            rpr = None if ppr is None else ppr.find(W + "rPr")
            hidden = rpr is not None and on(rpr.find(W + "vanish"))
            s = ps; seen = 0
            while not hidden and s in styles and seen < 12:
                hidden = styles[s][2]; s = styles[s][0]; seen += 1
            node = p; in_table = False
            while node in parent:
                node = parent[node]
                if node.tag == W + "tc": in_table = True
            flags = []
            if hidden: flags.append("문단표 숨김")
            if rpr is not None and rpr.find(W + "del") is not None: flags.append("문단표 삭제")
            if ppr is not None and ppr.find(W + "sectPr") is not None: flags.append("구역 나눔")
            if any(b.get(W + "type") == "page" for b in p.iter(W + "br")): flags.append("쪽 나눔")
            if any(True for _ in p.iter(W + "fldChar")) or any(True for _ in p.iter(W + "fldSimple")): flags.append("필드")
            kind = ("표 안 · " if in_table else "표 밖 · ") + src + " · " + (" + ".join(flags) if flags else "그냥 빈 문단")
        here[kind] += 1; total[kind] += 1
    if here:
        perdoc[os.path.basename(path)[:22]] = here
print("글자 없는 번호 문단 — 갈래별 (문서 %d)" % len(perdoc))
for k, n in total.most_common():
    print("  %5d  %s · 문서 %d" % (n, k, sum(1 for d in perdoc.values() if k in d)))
for name in ("dtf_annual_2024-25", "e374310fdb53db51d541c4", "ga_technical_148546"):
    for d, c in perdoc.items():
        if d.startswith(name[:22]):
            print(name, dict(c))
