"""항목마다 대상 문단의 스타일 · 실효 outlineLvl · toc N 을 모두 찍는다."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from v79_a import (load, style_table, style_outline, para_text, q, W)
import xml.etree.ElementTree as ET


def run(path):
    doc, sty = load(path)
    tbl = style_table(sty)
    body = doc.find(q("body"))
    paras = list(doc.iter(q("p")))

    # 필드 지시
    chunks = []
    for el in doc.iter():
        if el.tag == q("instrText"):
            chunks.append(el.text or "")
        elif el.tag == q("fldChar"):
            chunks.append("\x00")
        elif el.tag == q("fldSimple"):
            chunks.append("\x00" + (el.get(q("instr")) or "") + "\x00")
    joined = "".join(chunks)
    allf = [s.strip() for s in joined.split("\x00") if s.strip()]
    tc = [s for s in allf if s.upper().startswith("TC")]
    print("TC 필드 수 =", len(tc), tc[:5])

    depth = 0
    in_toc = 0
    cache = []
    for p in paras:
        if in_toc > 0:
            cache.append(p)
        started = False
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
                    started = True
        if started and p not in cache:
            cache.append(p)

    bm = {}
    for p in paras:
        for b in p.iter(q("bookmarkStart")):
            n = b.get(q("name"))
            if n and n not in bm:
                bm[n] = p
    flat = list(body)
    for i, el in enumerate(flat):
        if el.tag == q("bookmarkStart"):
            n = el.get(q("name"))
            if not n or n in bm:
                continue
            for j in range(i + 1, len(flat)):
                if flat[j].tag == q("p"):
                    bm[n] = flat[j]
                    break
                sub = list(flat[j].iter(q("p")))
                if sub:
                    bm[n] = sub[0]
                    break

    def eff(p):
        ppr = p.find(q("pPr"))
        if ppr is not None:
            ol = ppr.find(q("outlineLvl"))
            if ol is not None:
                return int(ol.get(q("val"))), "직접"
            ps = ppr.find(q("pStyle"))
            if ps is not None:
                l, s = style_outline(ps.get(q("val")), tbl)
                if l is not None:
                    return l, "스타일"
        return None, "없음"

    def tocn(p):
        ppr = p.find(q("pPr"))
        if ppr is None:
            return None
        ps = ppr.find(q("pStyle"))
        if ps is None:
            return None
        sid = ps.get(q("val"))
        nm = tbl.get(sid, (None,))[0]
        if nm and nm.lower().startswith("toc ") and nm[4:].strip().isdigit():
            return int(nm[4:].strip())
        return None

    n = 0
    print("%3s %-18s %-5s %-24s %-6s %-8s %s" %
          ("#", "앵커", "tocN", "대상스타일ID", "실효", "출처", "글자"))
    for p in cache:
        anchors = [h.get(q("anchor")) for h in p.iter(q("hyperlink"))
                   if h.get(q("anchor"))]
        for it in p.iter(q("instrText")):
            s = (it.text or "").strip()
            if s.upper().startswith("PAGEREF"):
                pp = s.split()
                if len(pp) > 1:
                    anchors.append(pp[1])
        if not anchors:
            continue
        n += 1
        tgt = None
        for a in anchors:
            if a in bm:
                tgt = bm[a]
                break
        if tgt is None:
            print("%3d %-18s %-5s %s" % (n, anchors[0], tocn(p), "앵커없음"))
            continue
        pprt = tgt.find(q("pPr"))
        pst = pprt.find(q("pStyle")) if pprt is not None else None
        sid = pst.get(q("val")) if pst is not None else None
        nm = tbl.get(sid, (None,))[0]
        e, src = eff(tgt)
        print("%3d %-18s %-5s %-24s %-6s %-8s %s" %
              (n, anchors[0], tocn(p), str(sid) + "(" + str(nm) + ")",
               str(e), src, para_text(tgt)[:40]))


run(sys.argv[1])
