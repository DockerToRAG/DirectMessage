# -*- coding: utf-8 -*-
"""자동번호 시험 문서 — 꼬리표 문단의 번호 근거와 번호 정의를 찍는다 (원문만 · 제품 import 없음)."""
import re, sys, zipfile
import xml.etree.ElementTree as ET
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
z = zipfile.ZipFile(sys.argv[1])
want = set(sys.argv[2:])
num = ET.fromstring(z.read("word/numbering.xml"))
sty = ET.fromstring(z.read("word/styles.xml"))
doc = ET.fromstring(z.read("word/document.xml"))
def v(node, name="val"):
    return None if node is None else node.get(W + name)
absd = {}
for a in num.findall(W + "abstractNum"):
    lv = {}
    for l in a.findall(W + "lvl"):
        bits = ["fmt=%s" % v(l.find(W + "numFmt")), "text=%r" % v(l.find(W + "lvlText")), "start=%s" % v(l.find(W + "start"))]
        for extra in ("lvlRestart", "isLgl", "pStyle", "suff"):
            e = l.find(W + extra)
            if e is not None:
                bits.append("%s=%s" % (extra, v(e) if v(e) is not None else "on"))
        lv[int(l.get(W + "ilvl"))] = " ".join(bits)
    link = [x for x in ("numStyleLink", "styleLink") if a.find(W + x) is not None]
    absd[a.get(W + "abstractNumId")] = (lv, ["%s=%s" % (x, v(a.find(W + x))) for x in link])
nums = {}
for n in num.findall(W + "num"):
    ov = []
    for o in n.findall(W + "lvlOverride"):
        so = o.find(W + "startOverride")
        ov.append("ilvl%s%s%s" % (o.get(W + "ilvl"), " startOverride=%s" % v(so) if so is not None else "", " +lvl" if o.find(W + "lvl") is not None else ""))
    nums[n.get(W + "numId")] = (v(n.find(W + "abstractNumId")), ov)
snum = {}
for s in sty.findall(W + "style"):
    ppr = s.find(W + "pPr")
    np_ = None if ppr is None else ppr.find(W + "numPr")
    snum[s.get(W + "styleId")] = (v(s.find(W + "basedOn")), None if np_ is None else (v(np_.find(W + "numId")), v(np_.find(W + "ilvl"))))
TAG = re.compile(r"(N\d\d[a-z]?):")
parent = {c: p for p in doc.iter() for c in p}
def where(p):
    out = []
    node = p
    while node in parent:
        node = parent[node]
        t = node.tag.split("}")[1]
        if t in ("txbxContent", "tc", "ins", "del", "Fallback", "Choice", "sdtContent"):
            out.append(t)
    return ",".join(out)
used = set()
print("== 문단")
for p in doc.iter(W + "p"):
    if "Fallback" in where(p):
        continue
    text = "".join(t.text or "" for t in p.iter(W + "t")) + "".join(t.text or "" for t in p.iter(W + "delText"))
    m = TAG.search(text)
    ppr = p.find(W + "pPr")
    np_ = None if ppr is None else ppr.find(W + "numPr")
    ps = None if ppr is None else v(ppr.find(W + "pStyle"))
    if not m and np_ is None:
        continue
    tag = m.group(1) if m else "(꼬리표 없음)"
    if want and tag[:3] not in want and tag not in want:
        continue
    direct = None if np_ is None else (v(np_.find(W + "numId")), v(np_.find(W + "ilvl")))
    flags = []
    rpr = None if ppr is None else ppr.find(W + "rPr")
    if rpr is not None:
        for f in ("vanish", "ins", "del"):
            if rpr.find(W + f) is not None:
                flags.append("문단표 " + f)
    if any(r.find(W + "rPr") is not None and r.find(W + "rPr").find(W + "vanish") is not None for r in p.iter(W + "r")):
        flags.append("런 vanish")
    if any(True for _ in p.iter(W + "delText")):
        flags.append("delText")
    if not text.strip():
        flags.append("빈 문단")
    chain = []
    s = ps
    while s and s in snum and len(chain) < 6:
        chain.append("%s%s" % (s, "" if snum[s][1] is None else "[numId=%s ilvl=%s]" % snum[s][1]))
        s = snum[s][0]
    nid = direct[0] if direct else next((snum[c.split("[")[0]][1][0] for c in chain if "[" in c), None)
    if nid: used.add(nid)
    print("%-6s 직접=%s 스타일=%s 자리=%s %s" % (tag, direct, " > ".join(chain) or "-", where(p) or "-", " ".join(flags)))
print("== 번호 정의 (쓰인 것만)")
for nid in sorted(used, key=lambda x: int(x) if x.isdigit() else 0):
    if nid not in nums:
        print("numId", nid, "정의 없음"); continue
    a, ov = nums[nid]
    lv, link = absd.get(a, ({}, []))
    print("numId %s → abstract %s %s %s" % (nid, a, " ".join(ov), " ".join(link)))
    for i in sorted(lv):
        print("    L%d %s" % (i, lv[i]))
