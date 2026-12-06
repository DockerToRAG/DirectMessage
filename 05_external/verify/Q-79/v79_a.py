"""검증자 독립 코드 — 감독의 다섯 수를 zipfile+xml.etree 로 다시 낸다.

제품을 import 하지 않는다. 작업자 도구도 쓰지 않는다.
"""
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def q(t):
    return W + t


def load(path):
    with zipfile.ZipFile(path) as z:
        doc = ET.fromstring(z.read("word/document.xml"))
        try:
            sty = ET.fromstring(z.read("word/styles.xml"))
        except KeyError:
            sty = None
    return doc, sty


def style_table(sty):
    """styleId -> (name, basedOn, outlineLvl_or_None)"""
    out = {}
    if sty is None:
        return out
    for s in sty.iter(q("style")):
        sid = s.get(q("styleId"))
        nm = s.find(q("name"))
        name = nm.get(q("val")) if nm is not None else None
        bo = s.find(q("basedOn"))
        based = bo.get(q("val")) if bo is not None else None
        lvl = None
        ppr = s.find(q("pPr"))
        if ppr is not None:
            ol = ppr.find(q("outlineLvl"))
            if ol is not None:
                lvl = int(ol.get(q("val")))
        out[sid] = (name, based, lvl)
    return out


def style_outline(sid, tbl, seen=None):
    """스타일 상속을 타고 올라가 outlineLvl 을 찾는다."""
    seen = seen or set()
    while sid and sid in tbl and sid not in seen:
        seen.add(sid)
        name, based, lvl = tbl[sid]
        if lvl is not None:
            return lvl, sid
        sid = based
    return None, None


def para_text(p):
    buf = []
    for t in p.iter(q("t")):
        buf.append(t.text or "")
    return "".join(buf)


def instr_of(p):
    """문단 안의 필드 지시 글자 (w:instrText + w:fldSimple/@w:instr)"""
    out = []
    for it in p.iter(q("instrText")):
        out.append(it.text or "")
    for fs in p.iter(q("fldSimple")):
        out.append(fs.get(q("instr")) or "")
    return out


def main(path):
    doc, sty = load(path)
    tbl = style_table(sty)
    body = doc.find(q("body"))
    paras = list(doc.iter(q("p")))

    # ── 1. TOC 선언 ────────────────────────────────────────────────
    # 문서 전체의 필드 지시 글자를 이어 붙여 TOC 를 찾는다.
    chunks = []
    for el in doc.iter():
        if el.tag == q("instrText"):
            chunks.append(el.text or "")
        elif el.tag == q("fldChar"):
            chunks.append("\x00")  # 필드 경계
        elif el.tag == q("fldSimple"):
            chunks.append("\x00" + (el.get(q("instr")) or "") + "\x00")
    joined = "".join(chunks)
    decls = [s.strip() for s in joined.split("\x00")
             if s.strip().upper().startswith("TOC")]
    print("[1] TOC 선언 수 =", len(decls))
    for d in decls:
        print("    ", repr(d[:300]))
        print("      \\o 있나:", "\\o" in d, " \\t 있나:", "\\t" in d)

    # ── 2. 캐시 항목: TOC 필드 결과 구역의 하이퍼링크 앵커 ───────────
    # 필드 깊이를 세어 TOC 필드의 결과 구역에 든 문단을 모은다.
    depth = 0
    in_toc = 0
    cache_paras = []
    for p in paras:
        # 문단 안의 fldChar 를 순서대로 훑는다
        started_here = False
        mine = []
        for el in p.iter():
            if el.tag == q("fldChar"):
                mine.append(el.get(q("fldCharType")))
            elif el.tag == q("instrText"):
                mine.append(("instr", el.text or ""))
        # 문단 진입 시점에 TOC 안이면 캐시 항목 후보
        if in_toc > 0:
            cache_paras.append(p)
        for m in mine:
            if m == "begin":
                depth += 1
            elif m == "end":
                if in_toc > 0 and depth <= in_toc:
                    in_toc = 0
                depth = max(0, depth - 1)
            elif isinstance(m, tuple):
                if m[1].strip().upper().startswith("TOC") and in_toc == 0:
                    in_toc = depth
                    started_here = True
        if started_here and p not in cache_paras:
            cache_paras.append(p)

    # 캐시 항목 = 그 구역 안에서 hyperlink anchor 를 가진 문단
    entries = []
    for p in cache_paras:
        anchors = []
        for h in p.iter(q("hyperlink")):
            a = h.get(q("anchor"))
            if a:
                anchors.append(a)
        # PAGEREF 도 앵커를 들고 있다
        for it in p.iter(q("instrText")):
            s = (it.text or "").strip()
            if s.upper().startswith("PAGEREF"):
                parts = s.split()
                if len(parts) > 1:
                    anchors.append(parts[1])
        if anchors:
            entries.append((p, anchors))
    print("[2] 캐시 항목(앵커를 가진 문단) =", len(entries))

    # ── 책갈피 이름 -> 문단 ────────────────────────────────────────
    # 문서 순서로 bookmarkStart 를 훑어 그 뒤 문단을 잇는다.
    bm_to_para = {}
    # 각 문단 안의 bookmarkStart
    for idx, p in enumerate(paras):
        for b in p.iter(q("bookmarkStart")):
            nm = b.get(q("name"))
            if nm and nm not in bm_to_para:
                bm_to_para[nm] = p
    # 문단 밖(본문 직계)의 bookmarkStart → 다음 문단
    flat = list(body)
    for i, el in enumerate(flat):
        if el.tag == q("bookmarkStart"):
            nm = el.get(q("name"))
            if not nm or nm in bm_to_para:
                continue
            for j in range(i + 1, len(flat)):
                nxt = flat[j].find(q("p")) if flat[j].tag != q("p") else flat[j]
                if flat[j].tag == q("p"):
                    bm_to_para[nm] = flat[j]
                    break
                sub = list(flat[j].iter(q("p")))
                if sub:
                    bm_to_para[nm] = sub[0]
                    break

    # ── 3·4. 항목마다 실효 outlineLvl 과 toc N ─────────────────────
    def eff_outline(p):
        """직접 선언이 스타일을 덮는다. (값, 출처)"""
        ppr = p.find(q("pPr"))
        if ppr is not None:
            ol = ppr.find(q("outlineLvl"))
            if ol is not None:
                return int(ol.get(q("val"))), "직접"
            ps = ppr.find(q("pStyle"))
            if ps is not None:
                lvl, src = style_outline(ps.get(q("val")), tbl)
                if lvl is not None:
                    return lvl, "스타일:" + str(src)
        return None, "없음"

    def toc_n(p):
        """항목 문단 자신의 스타일 w:name 이 'toc N' 인가"""
        ppr = p.find(q("pPr"))
        if ppr is None:
            return None, "pPr 없다"
        ps = ppr.find(q("pStyle"))
        if ps is None:
            return None, "pStyle 없다"
        sid = ps.get(q("val"))
        name = tbl.get(sid, (None, None, None))[0]
        if name and name.lower().startswith("toc ") and name[4:].strip().isdigit():
            return int(name[4:].strip()), "이름:" + name
        if sid and sid.upper().startswith("TOC") and sid[3:].isdigit():
            return int(sid[3:]), "ID:" + sid
        return None, "이름=" + repr(name) + " ID=" + repr(sid)

    from collections import Counter
    eff_dist = Counter()
    agree = 0
    disagree = []
    nine = []
    unresolved = 0
    for i, (p, anchors) in enumerate(entries, 1):
        tn, tsig = toc_n(p)
        tgt = None
        for a in anchors:
            if a in bm_to_para:
                tgt = bm_to_para[a]
                break
        if tgt is None:
            unresolved += 1
            eff_dist["앵커못찾음"] += 1
            continue
        ev, esrc = eff_outline(tgt)
        eff_dist[ev] += 1
        if ev == 9:
            # 스타일이 선언한 값도 같이 본다
            pprt = tgt.find(q("pPr"))
            pst = pprt.find(q("pStyle")) if pprt is not None else None
            ssid = pst.get(q("val")) if pst is not None else None
            slvl, ssrc = style_outline(ssid, tbl)
            nine.append((i, anchors[0], tn, tsig, ssid, slvl,
                          para_text(tgt)[:60]))
        else:
            if tn is not None and ev is not None and tn == ev + 1:
                agree += 1
            else:
                disagree.append((i, anchors[0], tn, ev, esrc,
                                 para_text(tgt)[:50]))
    print("[3] 실효 outlineLvl 분포:", dict(eff_dist))
    print("    앵커 못 찾음 =", unresolved)
    print("[3] 실효 9 가 아닌 항목: toc N == 실효+1 맞음 =", agree,
          " 어긋남 =", len(disagree))
    for d in disagree:
        print("      어긋남:", d)
    print("[4] 실효 9 인 항목 =", len(nine))
    for n in nine:
        print("      항목", n[0], "앵커", n[1], "tocN", n[2], "(", n[3], ")",
              "스타일", n[4], "스타일outlineLvl", n[5], "|", n[6])


if __name__ == "__main__":
    main(sys.argv[1])
