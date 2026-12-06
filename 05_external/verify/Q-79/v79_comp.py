"""55a8de25 의 캐시가 **현행 선언의 함수인가** — 범위 안 문단을 빠짐없이 모았는가.

H1(감독): `\\o` 는 실효 outlineLvl 로 모은다 → 직접 9 는 빠진다 → 캐시가 낡았다
H2       : `\\o` 는 스타일이 선언한 outlineLvl 로 모은다 → 캐시는 지금 것이다

두 가설이 예측을 달리하는 자리를 수로 적는다.
"""
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v79_scan import q, style_table, style_outline, text_of   # noqa: E402

PATH = ("05_external/data/docx-corpus/files/"
        "55a8de2508e3b539a9be7edce34ce053aaad42d08c8222b0dcf65b5ef17bc85f.docx")

with zipfile.ZipFile(PATH) as z:
    doc = ET.fromstring(z.read("word/document.xml"))
    sty = ET.fromstring(z.read("word/styles.xml"))
tbl = style_table(sty)
body = doc.find(q("body"))
paras = list(doc.iter(q("p")))

depth = 0
in_toc = 0
cache = set()
for p in paras:
    if in_toc > 0:
        cache.add(id(p))
    for el in p.iter():
        if el.tag == q("fldChar"):
            t = el.get(q("fldCharType"))
            if t == "begin":
                depth += 1
            elif t == "end":
                if in_toc > 0 and depth <= in_toc:
                    in_toc = 0
                depth = max(0, depth - 1)
        elif el.tag == q("instrText"):
            s = (el.text or "").strip().upper()
            if s.startswith("TOC") and in_toc == 0:
                in_toc = depth
                cache.add(id(p))

anchors = set()
for p in paras:
    if id(p) not in cache:
        continue
    for h in p.iter(q("hyperlink")):
        a = h.get(q("anchor"))
        if a:
            anchors.add(a)
    for it in p.iter(q("instrText")):
        s = (it.text or "").strip()
        if s.upper().startswith("PAGEREF"):
            pp = s.split()
            if len(pp) > 1:
                anchors.add(pp[1])

tally = Counter()
missing = []
for p in paras:
    if id(p) in cache:
        continue
    ppr = p.find(q("pPr"))
    d = s = None
    sid = None
    if ppr is not None:
        ol = ppr.find(q("outlineLvl"))
        if ol is not None:
            try:
                d = int(ol.get(q("val")))
            except (TypeError, ValueError):
                d = None
        ps = ppr.find(q("pStyle"))
        if ps is not None:
            sid = ps.get(q("val"))
            s = style_outline(sid, tbl)
    eff = d if d is not None else s
    own = [b.get(q("name")) for b in p.iter(q("bookmarkStart"))
           if b.get(q("name"))]
    hit = any(a in anchors for a in own)
    # H1 이 모아야 하는 것 = 실효 0..8
    h1 = eff is not None and 0 <= eff <= 8
    # H2 가 모아야 하는 것 = 스타일 0..8
    h2 = s is not None and 0 <= s <= 8
    if h1 or h2:
        tally[("H1모은다" if h1 else "-", "H2모은다" if h2 else "-",
               "캐시가가리킨다" if hit else "캐시가안가리킨다")] += 1
        if not hit:
            missing.append((sid, d, s, eff, text_of(p)[:50]))

print("캐시 구역 밖 · 범위 안(H1 또는 H2) 문단 분류:")
for k, v in sorted(tally.items(), key=lambda x: str(x[0])):
    print("   ", k, v)
print()
print("캐시가 가리키지 않는 범위 안 문단 =", len(missing))
by = Counter()
for sid, d, s, eff, txt in missing:
    by[(sid, d, s)] += 1
for k, v in sorted(by.items(), key=lambda x: str(x[0]))[:40]:
    print("    스타일=%-22s 직접=%-5s 스타일값=%-4s  %d개" % (k[0], k[1], k[2], v))
print()
print("보기 10:")
for m in missing[:10]:
    print("   ", m)
