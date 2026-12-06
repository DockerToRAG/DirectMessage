"""`\\o` 캐시가 있는 문서에서 **직접 outlineLvl 9** 문단이 캐시에 들었는가 / 빠졌는가.

감독의 추론("직접 9 는 \\o 가 모으지 않는다 → 캐시가 낡았다")을 가르는 측정이다.
빠진 실례가 있으면 감독 쪽, 든 실례만 있으면 가를 수 없다.
"""
import glob
import os
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v79_scan import q, style_table, style_outline, text_of   # noqa: E402


def one(path):
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "word/document.xml" not in names:
                return None
            doc = ET.fromstring(z.read("word/document.xml"))
            sty = (ET.fromstring(z.read("word/styles.xml"))
                   if "word/styles.xml" in names else None)
    except Exception:                               # noqa: BLE001
        return None
    tbl = style_table(sty)
    body = doc.find(q("body"))
    if body is None:
        return None
    paras = list(doc.iter(q("p")))

    chunks = []
    for el in doc.iter():
        if el.tag == q("instrText"):
            chunks.append(el.text or "")
        elif el.tag == q("fldChar"):
            chunks.append("\x00")
        elif el.tag == q("fldSimple"):
            chunks.append("\x00" + (el.get(q("instr")) or "") + "\x00")
    decls = [s.strip() for s in "".join(chunks).split("\x00")
             if s.strip().upper().startswith("TOC")]
    if not decls:
        return None
    has_o = any("\\o" in d for d in decls)
    has_t = any("\\t" in d for d in decls)
    if not has_o or has_t:
        return None          # `\o` 만인 문서로 좁힌다

    # 캐시 구역 문단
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

    # 캐시가 가리키는 앵커 집합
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

    res = []
    for p in paras:
        if id(p) in cache:
            continue
        ppr = p.find(q("pPr"))
        if ppr is None:
            continue
        ol = ppr.find(q("outlineLvl"))
        if ol is None:
            continue
        try:
            d = int(ol.get(q("val")))
        except (TypeError, ValueError):
            continue
        if d != 9:
            continue
        ps = ppr.find(q("pStyle"))
        sid = ps.get(q("val")) if ps is not None else None
        s = style_outline(sid, tbl)
        own = [b.get(q("name")) for b in p.iter(q("bookmarkStart"))
               if b.get(q("name"))]
        hit = any(a in anchors for a in own)
        res.append((path, sid, s, bool(own), hit, text_of(p)[:40]))
    return res


def main():
    paths = sorted(p for p in glob.glob("05_external/data/**/*.docx",
                                        recursive=True) if "~$" not in p)
    tally = Counter()
    rows = []
    for p in paths:
        r = one(p)
        if r is None:
            continue
        tally["문서(\\o 만)"] += 1
        for row in r:
            rows.append(row)
    print("#", dict(tally))
    print("## `\\o` 만인 문서에서 **캐시 구역 밖**의 직접 outlineLvl 9 문단 =",
          len(rows))
    sub = Counter()
    for path, sid, s, own, hit, txt in rows:
        key = ("스타일값=" + str(s), "책갈피있다" if own else "책갈피없다",
               "캐시가가리킨다" if hit else "캐시가안가리킨다")
        sub[key] += 1
    for k, v in sorted(sub.items(), key=lambda x: str(x[0])):
        print("   ", k, v)
    print()
    print("### 그 가운데 스타일이 0..8 을 선언한 것(= 갈리는 자리)만")
    for path, sid, s, own, hit, txt in rows:
        if s is not None and s != 9:
            print("   %-20s 스타일=%-18s 스타일값=%-3s 책갈피=%-5s "
                  "캐시가가리킴=%-5s | %s"
                  % (path.split("/")[-1][:18], str(sid)[:18], s, own, hit, txt))


main()
