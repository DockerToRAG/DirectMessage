"""전수 스캔 — `\\o` 목차 캐시가 직접 `outlineLvl` 을 따르는가, 스타일을 따르는가.

감독의 추론("직접 9 가 렌더 뒤에 붙었다 = 캐시가 낡았다")을 깨는 반례를 찾는다.
제품을 import 하지 않는다.
"""
import glob
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def q(t):
    return W + t


def style_table(sty):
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
                try:
                    lvl = int(ol.get(q("val")))
                except (TypeError, ValueError):
                    lvl = None
        out[sid] = (name, based, lvl)
    return out


def style_outline(sid, tbl):
    seen = set()
    while sid and sid in tbl and sid not in seen:
        seen.add(sid)
        name, based, lvl = tbl[sid]
        if lvl is not None:
            return lvl
        sid = based
    return None


def text_of(p):
    return "".join(t.text or "" for t in p.iter(q("t")))


def scan(path):
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "word/document.xml" not in names:
                return None
            doc = ET.fromstring(z.read("word/document.xml"))
            sty = (ET.fromstring(z.read("word/styles.xml"))
                   if "word/styles.xml" in names else None)
    except Exception as e:                      # noqa: BLE001
        return ("오류", path, repr(e)[:60])

    tbl = style_table(sty)
    body = doc.find(q("body"))
    if body is None:
        return None
    paras = list(doc.iter(q("p")))

    # 필드 지시 모으기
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
    has_u = any("\\u" in d for d in decls)

    # 캐시 구역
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

    def direct_and_style(p):
        """(직접값, 스타일값)"""
        d = s = None
        ppr = p.find(q("pPr"))
        if ppr is not None:
            ol = ppr.find(q("outlineLvl"))
            if ol is not None:
                try:
                    d = int(ol.get(q("val")))
                except (TypeError, ValueError):
                    d = None
            ps = ppr.find(q("pStyle"))
            if ps is not None:
                s = style_outline(ps.get(q("val")), tbl)
        return d, s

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
        if sid and sid.upper().startswith("TOC") and sid[3:].isdigit():
            return int(sid[3:])
        return None

    rows = []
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
        tn = tocn(p)
        tgt = None
        for a in anchors:
            if a in bm:
                tgt = bm[a]
                break
        if tgt is None:
            rows.append(("앵커못찾음", tn, None, None, ""))
            continue
        d, s = direct_and_style(tgt)
        rows.append(("ok", tn, d, s, text_of(tgt)[:40]))
    return (path, decls, has_o, has_t, has_u, rows)


def main(paths):
    kinds = Counter()
    # 직접값과 스타일값이 갈리는 항목
    split = []
    nine_in_cache = []
    docs = 0
    for path in paths:
        r = scan(path)
        if r is None:
            continue
        if r[0] == "오류":
            kinds["읽기오류"] += 1
            continue
        path, decls, has_o, has_t, has_u, rows = r
        docs += 1
        shape = ("o+t" if has_o and has_t else
                 "o만" if has_o else "t만" if has_t else "그외")
        for st, tn, d, s, txt in rows:
            if st != "ok":
                kinds["앵커못찾음"] += 1
                continue
            if tn is None:
                kinds["tocN없음"] += 1
                continue
            eff = d if d is not None else s
            if eff == 9:
                nine_in_cache.append((path, shape, has_u, tn, d, s, txt))
            if d is not None and s is not None and d != s:
                split.append((path, shape, has_u, tn, d, s, txt))
            kinds["항목"] += 1
    print("# 문서(TOC 선언 있음) =", docs, " 갈래 =", dict(kinds))
    print()
    print("## 직접 outlineLvl != 스타일 outlineLvl 인 캐시 항목 =", len(split))
    agree_direct = agree_style = neither = 0
    for path, shape, u, tn, d, s, txt in split:
        md = (tn == d + 1)
        ms = (tn == s + 1)
        if md and not ms:
            agree_direct += 1
        elif ms and not md:
            agree_style += 1
        elif md and ms:
            pass
        else:
            neither += 1
        print("   %-14s u=%-5s tocN=%-3s 직접=%-3s 스타일=%-3s "
              "직접+1맞나=%-5s 스타일+1맞나=%-5s | %s | %s"
              % (shape, u, tn, d, s, md, ms, txt[:34], path.split("/")[-1][:18]))
    print("   >>> 캐시가 직접값을 따른 항목 =", agree_direct,
          " 스타일값을 따른 항목 =", agree_style, " 둘 다 아님 =", neither)
    print()
    print("## 실효 outlineLvl 9 인데 캐시에 든 항목 =", len(nine_in_cache))
    bysh = Counter()
    for path, shape, u, tn, d, s, txt in nine_in_cache:
        bysh[(shape, u, "직접9" if d == 9 else "스타일9")] += 1
    for k, v in sorted(bysh.items(), key=lambda x: str(x[0])):
        print("   ", k, v)


if __name__ == "__main__":
    args = sys.argv[1:]
    if args:
        paths = args
    else:
        paths = sorted(p for p in glob.glob("05_external/data/**/*.docx",
                                           recursive=True)
                       if "~$" not in p)
    main(paths)
