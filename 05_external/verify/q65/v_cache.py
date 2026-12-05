# -*- coding: utf-8 -*-
"""Q-65 검증 · `TOC` 결과 캐시를 **독립으로** 읽는다.

`q65_cache.py` 를 import 하지 않는다. 제품도 import 하지 않는다.
`zipfile` + `xml.etree` 뿐이다. 규칙 N·C 를 내가 다시 적어 구현한다.

규칙 N (내가 읽어 적은 것):
  1. 항목 = `w:hyperlink[@w:anchor^='_Toc']`
  2. 항목 안을 문서 순서로 훑어 `w:t` 글자 · `w:tab` · `w:fldChar` · `w:instrText`
  3. `w:tab` 으로 조각을 가른다
  4. `PAGEREF` 필드의 **결과 구역** 글자가 든 조각 **전체**를 쪽으로 뗀다
     (여럿이면 마지막 것)
  5. 남은 조각의 뒤쪽 빈 조각을 버린다. 둘 이상 → 첫 조각이 번호,
     나머지를 이어 붙인 것이 제목. 하나 → 번호 없음

규칙 C: 앵커가 가리키는 **책갈피 구간**의 글자와 견준다. **공백을 전부 없앤 꼴**.
"""

import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def squeeze(text):
    """공백을 전부 없앤 꼴."""
    one = unicodedata.normalize("NFC", text or "")
    one = one.replace(" ", " ").replace("‑", "-")
    return "".join(one.split())


def split_entry(link):
    """규칙 N. `(번호, 제목, 쪽, 조각수)` 를 낸다."""
    # (종류, 값) 열을 문서 순서로 만든다
    seq = []
    for node in link.iter():
        if node.tag == W + "t":
            seq.append(("t", node.text or ""))
        elif node.tag == W + "tab":
            seq.append(("tab", None))
        elif node.tag == W + "instrText":
            seq.append(("i", node.text or ""))
        elif node.tag == W + "fldChar":
            seq.append(("f", node.get(W + "fldCharType") or ""))
    # 조각으로 가르면서, 각 조각이 PAGEREF 결과 글자를 담는지 표시한다
    frags = [{"text": "", "pageref": False}]
    depth = []          # [instr 글자, 결과 구역인가]
    for kind, value in seq:
        if kind == "f":
            if value == "begin":
                depth.append(["", False])
            elif value == "separate":
                if depth:
                    depth[-1][1] = True
            elif value == "end":
                if depth:
                    depth.pop()
        elif kind == "i":
            if depth:
                depth[-1][0] += value
        elif kind == "tab":
            frags.append({"text": "", "pageref": False})
        elif kind == "t":
            frags[-1]["text"] += value
            if any(d[1] and "PAGEREF" in d[0].upper() for d in depth):
                frags[-1]["pageref"] = True
    # 쪽 조각 = PAGEREF 결과가 든 조각. 여럿이면 마지막
    page_at = None
    for i, frag in enumerate(frags):
        if frag["pageref"]:
            page_at = i
    page = frags[page_at]["text"].strip() if page_at is not None else ""
    body = [f["text"] for i, f in enumerate(frags) if i != page_at]
    while body and not body[-1].strip():
        body.pop()
    if len(body) >= 2:
        return body[0].strip(), "".join(body[1:]).strip(), page, len(body)
    if len(body) == 1:
        return "", body[0].strip(), page, 1
    return "", "", page, 0


def bookmark_spans(root):
    """본문 `_Toc` 책갈피 → 구간 글자 목록. 캐시 항목(하이퍼링크) 안은 뺀다."""
    skip = set()
    for link in root.iter(W + "hyperlink"):
        for node in link.iter(W + "bookmarkStart"):
            skip.add(id(node))
    out = {}
    open_marks = {}
    for node in root.iter():
        if node.tag == W + "bookmarkStart":
            name = node.get(W + "name") or ""
            if id(node) in skip or not name.startswith("_Toc"):
                continue
            box = []
            open_marks[node.get(W + "id") or ""] = box
            out.setdefault(name, []).append(box)
        elif node.tag == W + "bookmarkEnd":
            open_marks.pop(node.get(W + "id") or "", None)
        elif node.tag == W + "t":
            for box in open_marks.values():
                box.append(node.text or "")
    return {k: ["".join(b) for b in v] for k, v in out.items()}


def toc_decls(root):
    """`TOC` 필드 선언 수."""
    count = 0
    for node in root.iter(W + "instrText"):
        head = (node.text or "").lstrip()
        if head.upper().startswith("TOC") and (
                len(head) == 3 or not head[3].isalnum()):
            count += 1
    for node in root.iter(W + "fldSimple"):
        head = (node.get(W + "instr") or "").lstrip()
        if head.upper().startswith("TOC") and (
                len(head) == 3 or not head[3].isalnum()):
            count += 1
    return count


def read(path):
    with zipfile.ZipFile(path) as zf:
        if "word/document.xml" not in zf.namelist():
            raise ValueError("no document.xml")
        root = ET.fromstring(zf.read("word/document.xml"))
    spans = bookmark_spans(root)
    rows = []
    for link in root.iter(W + "hyperlink"):
        anchor = link.get(W + "anchor") or ""
        if not anchor.startswith("_Toc"):
            continue
        number, title, page, nfrag = split_entry(link)
        got = spans.get(anchor)
        span = got[0] if got else None
        if span is None:
            check = "ghost"
        elif squeeze(title) == squeeze(span):
            check = "split-ok"
        elif squeeze(number + title) == squeeze(span):
            check = "typed"
        else:
            check = "skew"
        rows.append({"anchor": anchor, "number": number, "title": title,
                     "page": page, "frags": nfrag, "check": check,
                     "span": span})
    return rows, spans, toc_decls(root)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "one":
        rows, spans, decls = read(sys.argv[2])
        print("decls=%d entries=%d bodymarks=%d" % (decls, len(rows), len(spans)))
        for i, r in enumerate(rows, 1):
            print("%3d %-18s num=%-10r title=%-46r page=%-5r frag=%d %s"
                  % (i, r["anchor"], r["number"], r["title"][:44], r["page"],
                     r["frags"], r["check"]))
    elif mode == "census":
        paths = [l.rstrip("\n") for l in open(sys.argv[2], encoding="utf-8")
                 if l.strip()]
        tot = {"paths": len(paths), "read": 0, "fail": 0, "decl": 0,
               "havecache": 0, "declempty": 0, "entries": 0, "numbered": 0,
               "oracle": 0, "splitok": 0, "typed": 0, "skew": 0,
               "skewnum": 0, "ghost": 0, "docnum": 0, "docoracle": 0,
               "stale": 0}
        per = []
        fails = []
        for p in paths:
            try:
                rows, spans, decls = read(p)
            except Exception as exc:
                tot["fail"] += 1
                fails.append((p, repr(exc)))
                continue
            tot["read"] += 1
            if decls:
                tot["decl"] += 1
            if not rows:
                if decls:
                    tot["declempty"] += 1
                continue
            tot["havecache"] += 1
            num = [r for r in rows if r["number"]]
            orc = [r for r in rows if r["number"] and r["check"] == "split-ok"]
            sk = [r for r in rows if r["check"] == "skew"]
            gh = [r for r in rows if r["check"] == "ghost"]
            ty = [r for r in rows if r["check"] == "typed"]
            ok = [r for r in rows if r["check"] == "split-ok"]
            tot["entries"] += len(rows)
            tot["numbered"] += len(num)
            tot["oracle"] += len(orc)
            tot["splitok"] += len(ok)
            tot["typed"] += len(ty)
            tot["skew"] += len(sk)
            tot["skewnum"] += len([r for r in sk if r["number"]])
            tot["ghost"] += len(gh)
            if num:
                tot["docnum"] += 1
            if orc:
                tot["docoracle"] += 1
            if gh or sk:
                tot["stale"] += 1
            per.append((len(orc), p, len(rows), len(num), len(orc), len(ok),
                        len(ty), len(sk), len(gh), len(spans),
                        bool(gh or sk)))
        for k in ("paths", "read", "fail", "decl", "havecache", "declempty",
                  "entries", "numbered", "oracle", "splitok", "typed",
                  "skew", "skewnum", "ghost", "docnum", "docoracle",
                  "stale"):
            print("%-10s %d" % (k, tot[k]))
        print("--- per document (cache != 0) ---")
        for row in sorted(per, key=lambda r: (-r[0], r[1])):
            print("entries=%-4d num=%-4d oracle=%-4d ok=%-4d typed=%-4d "
                  "skew=%-3d ghost=%-3d marks=%-4d stale=%-5s %s"
                  % (row[2], row[3], row[4], row[5], row[6], row[7], row[8],
                     row[9], row[10], row[1]))
        if fails:
            print("--- read failures ---")
            for p, why in fails:
                print(p, why)
