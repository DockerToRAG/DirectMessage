# -*- coding: utf-8 -*-
"""검증 전용 — `numbering.xml` 과 `document.xml` 을 **원문 직독**한다.
제품을 import 하지 않는다 (`zipfile` + `xml.etree`).
"""
import argparse, zipfile, collections
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

ap = argparse.ArgumentParser()
ap.add_argument("--docx", required=True)
a = ap.parse_args()

z = zipfile.ZipFile(a.docx)
num = ET.fromstring(z.read("word/numbering.xml"))
doc = ET.fromstring(z.read("word/document.xml"))

# numId -> (abstractNumId, {ilvl: (startOverride, start_of_override_lvl)})
nums = {}
for n in num.iter(W + "num"):
    nid = n.get(W + "numId")
    an = n.find(W + "abstractNumId")
    ab = an.get(W + "val") if an is not None else None
    ov = {}
    for lo in n.findall(W + "lvlOverride"):
        il = int(lo.get(W + "ilvl"))
        so = lo.find(W + "startOverride")
        ov[il] = so.get(W + "val") if so is not None else None
    nums[nid] = (ab, ov)

# abstract -> {ilvl: start}
abst = {}
for an in num.iter(W + "abstractNum"):
    aid = an.get(W + "abstractNumId")
    lv = {}
    for l in an.findall(W + "lvl"):
        il = int(l.get(W + "ilvl"))
        st = l.find(W + "start")
        lt = l.find(W + "lvlText")
        lv[il] = (st.get(W + "val") if st is not None else None,
                  lt.get(W + "val") if lt is not None else None)
    abst[aid] = lv

# 본문에서 numId 가 쓰인 ilvl (직접 numPr 선언만 — 스타일 상속은 세지 않는다)
use = collections.defaultdict(collections.Counter)
body = doc.find(W + "body")
order = []
for i, p in enumerate(list(body)):
    if p.tag != W + "p":
        continue
    pr = p.find(W + "pPr")
    if pr is None:
        continue
    npr = pr.find(W + "numPr")
    if npr is None:
        continue
    nid = npr.find(W + "numId")
    il = npr.find(W + "ilvl")
    if nid is None:
        continue
    nv = nid.get(W + "val")
    iv = int(il.get(W + "val")) if il is not None else 0
    use[nv][iv] += 1
    order.append((i, nv, iv))

print("== w:num 선언 (abstractNumId · startOverride 선언 수준) ==")
for nid in sorted(nums, key=lambda x: int(x)):
    ab, ov = nums[nid]
    so = {k: v for k, v in sorted(ov.items())}
    if so:
        print("numId %-4s abstract %-4s override %s" % (nid, ab, so))
print()
print("== 추상 정의를 **여러 numId** 가 가리키는 자리 ==")
share = collections.defaultdict(list)
for nid, (ab, _) in nums.items():
    share[ab].append(nid)
for ab, ids in sorted(share.items(), key=lambda x: int(x[0] or -1)):
    if len(ids) > 1:
        print("abstract %-4s <- numId %s" % (ab, sorted(ids, key=int)))
print()
print("== 본문에서 numPr 로 직접 쓰인 (numId, ilvl) ==")
for nid in sorted(use, key=int):
    print("numId %-4s 쓰인 ilvl %s" % (nid, dict(sorted(use[nid].items()))))
print()
print("== numId 14·16 자세히 ==")
for nid in ("14", "16"):
    if nid not in nums:
        print("numId %s 없다" % nid); continue
    ab, ov = nums[nid]
    print("numId %s : abstract %s" % (nid, ab))
    print("   override 선언 수준 %d개 → %s"
          % (len(ov), dict(sorted(ov.items()))))
    print("   추상 정의 start/lvlText → %s"
          % {k: v for k, v in sorted(abst.get(ab, {}).items())})
    print("   본문에서 쓰인 ilvl → %s" % dict(sorted(use.get(nid, {}).items())))
print()
print("== 본문 차례 (numId 14/16 만) 앞 40개 ==")
n = 0
for i, nv, iv in order:
    if nv in ("14", "16"):
        print("  body[%d] numId=%s ilvl=%d" % (i, nv, iv))
        n += 1
        if n >= 40:
            break
