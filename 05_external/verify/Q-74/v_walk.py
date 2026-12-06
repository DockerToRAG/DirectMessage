"""검증자의 독립 코드 — 문단 전수 걸음. 제품을 import 하지 않는다.

실효 `numPr` 은 OOXML 대로 센다 — 문단 직접 `w:numPr` 이 이기고, 없으면
`w:pStyle` 의 `basedOn` 사슬에서 처음 만나는 `w:numPr` 이다. `ilvl` 은
그 `numPr` 이 적은 값이고 없으면 0 이다.

출력 TSV: 순번 \t 경로 \t numId \t abstract \t ilvl \t 출처 \t 글자수 \t
          표칸 \t startOverride \t start \t lvlText \t 책갈피
"""
import sys
import zipfile
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def load(docx, part):
    return ET.fromstring(zipfile.ZipFile(docx).read(part))


def numbering(docx):
    try:
        root = load(docx, "word/numbering.xml")
    except KeyError:
        return {}, {}
    num = {}
    for n in root.findall(W + "num"):
        nid = n.get(W + "numId")
        a = n.find(W + "abstractNumId")
        ov = {}
        for lo in n.findall(W + "lvlOverride"):
            so = lo.find(W + "startOverride")
            ov[int(lo.get(W + "ilvl"))] = (so.get(W + "val")
                                           if so is not None else None)
        num[nid] = (a.get(W + "val") if a is not None else None, ov)
    abst = {}
    for a in root.findall(W + "abstractNum"):
        lv = {}
        for l in a.findall(W + "lvl"):
            st = l.find(W + "start")
            lt = l.find(W + "lvlText")
            lv[int(l.get(W + "ilvl"))] = (
                st.get(W + "val") if st is not None else None,
                lt.get(W + "val") if lt is not None else None)
        abst[a.get(W + "abstractNumId")] = lv
    return num, abst


def styles(docx):
    try:
        root = load(docx, "word/styles.xml")
    except KeyError:
        return {}
    out = {}
    for s in root.findall(W + "style"):
        ppr = s.find(W + "pPr")
        npr = ppr.find(W + "numPr") if ppr is not None else None
        nid = ilvl = None
        if npr is not None:
            n = npr.find(W + "numId")
            i = npr.find(W + "ilvl")
            nid = n.get(W + "val") if n is not None else None
            ilvl = i.get(W + "val") if i is not None else None
        based = s.find(W + "basedOn")
        out[s.get(W + "styleId")] = (
            based.get(W + "val") if based is not None else None, nid, ilvl)
    return out


def eff_numpr(p, st):
    ppr = p.find(W + "pPr")
    if ppr is not None:
        npr = ppr.find(W + "numPr")
        if npr is not None:
            n = npr.find(W + "numId")
            i = npr.find(W + "ilvl")
            if n is not None:
                return (n.get(W + "val"),
                        int(i.get(W + "val")) if i is not None else 0,
                        "direct")
    # 스타일 사슬
    sid = None
    if ppr is not None:
        ps = ppr.find(W + "pStyle")
        sid = ps.get(W + "val") if ps is not None else None
    seen = set()
    while sid and sid in st and sid not in seen:
        seen.add(sid)
        based, nid, ilvl = st[sid]
        if nid is not None:
            return (nid, int(ilvl) if ilvl is not None else 0, "style")
        sid = based
    return None


def ptext(p):
    out = []
    for node in p.iter():
        if node.tag == W + "t":
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
        elif node.tag in (W + "br", W + "cr"):
            out.append("\n")
    return "".join(out)


def bookmarks(p):
    return [b.get(W + "name") for b in p.iter(W + "bookmarkStart")
            if b.get(W + "name")]


def walk(docx):
    """(순번, 경로, p요소, 표칸인가) 를 문서 순서로 낸다."""
    root = load(docx, "word/document.xml")
    body = root.find(W + "body")
    seq = [0]
    out = []

    def para(p, path, in_tbl):
        seq[0] += 1
        out.append((seq[0], path, p, in_tbl))

    def block(el, path, in_tbl):
        if el.tag == W + "p":
            para(el, path, in_tbl)
        elif el.tag == W + "tbl":
            ri = -1
            for row in el:
                if row.tag != W + "tr":
                    continue
                ri += 1
                ci = -1
                for cell in row:
                    if cell.tag != W + "tc":
                        continue
                    ci += 1
                    k = -1
                    for ch in cell:
                        if ch.tag not in (W + "p", W + "tbl", W + "sdt"):
                            continue
                        k += 1
                        block(ch, "%s.r%dc%d[%d]" % (path, ri, ci, k), True)
        elif el.tag == W + "sdt":
            cont = el.find(W + "sdtContent")
            if cont is None:
                return
            k = -1
            for ch in cont:
                if ch.tag not in (W + "p", W + "tbl", W + "sdt"):
                    continue
                k += 1
                block(ch, "%s.sdt[%d]" % (path, k), in_tbl)

    i = -1
    for ch in list(body):
        if ch.tag not in (W + "p", W + "tbl", W + "sdt"):
            continue
        i += 1
        block(ch, "body[%d]" % i, False)
    return out


def main():
    docx = sys.argv[1]
    num, abst = numbering(docx)
    st = styles(docx)
    rows = []
    for seq, path, p, in_tbl in walk(docx):
        got = eff_numpr(p, st)
        if got is None:
            continue
        nid, ilvl, src = got
        if nid in ("", "0") or nid not in num:
            continue
        a, ov = num[nid]
        so = ov.get(ilvl)
        start, lvltext = (abst.get(a, {}).get(ilvl, (None, None))
                          if a else (None, None))
        txt = ptext(p)
        rows.append(dict(seq=seq, path=path, nid=nid, abst=a, ilvl=ilvl,
                         src=src, nchar=len(txt.strip()), tbl=in_tbl,
                         so=so, start=start, lvltext=lvltext,
                         bm=",".join(x for x in bookmarks(p)
                                     if x.startswith("_Toc")) or ""))
    for r in rows:
        print("\t".join(str(r[k]) for k in
                        ("seq", "path", "nid", "abst", "ilvl", "src",
                         "nchar", "tbl", "so", "start", "lvltext", "bm")))


if __name__ == "__main__":
    main()
