# -*- coding: utf-8 -*-
"""**옛 눈**을 독립으로 다시 구현한다 — `q65_cache.py` 옛 판을 import 하지
않는다. 항목 = 문서 어디든 `@w:anchor` 가 `_Toc` 으로 시작하는 `w:hyperlink`.
본문 책갈피 = 하이퍼링크 **밖**의 `_Toc` 책갈피. 규칙 N 은 **뒤쪽만** 빈
조각을 버리고, 규칙 C 는 **길이 0 내림이 없다**.

낸다: 문서마다 항목·번호·오라클, 그리고 오라클 `(문서, 앵커)` 집합.
"""
import json
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def tn(el):
    t = el.tag
    return t[len(W):] if isinstance(t, str) and t.startswith(W) else t


def tight(text):
    one = unicodedata.normalize("NFC", text)
    one = one.replace(" ", " ").replace("‑", "-")
    return "".join(one.split())


def analyze(path):
    with zipfile.ZipFile(path) as ar:
        if "word/document.xml" not in ar.namelist():
            raise ValueError("word/document.xml 없다")
        root = ET.fromstring(ar.read("word/document.xml"))
    body = root.find(W + "body")
    base = body if body is not None else root
    parent = {}
    for el in base.iter():
        for ch in el:
            parent[id(ch)] = el

    def inside(el, name):
        cur = parent.get(id(el))
        while cur is not None:
            if tn(cur) == name:
                return cur
            cur = parent.get(id(cur))
        return None

    # 본문 책갈피 — 하이퍼링크 밖 · `_Toc` 앞머리
    marks = {}
    live = {}
    cur_para = [None]
    ptext = {}
    for p in base.iter(W + "p"):
        ptext[id(p)] = "".join(t.text or "" for t in p.iter(W + "t"))
    for el in base.iter():
        n = tn(el)
        if n == "p":
            cur_para[0] = el
        elif n == "bookmarkStart":
            name = el.get(W + "name") or ""
            if not name.startswith("_Toc") or inside(el, "hyperlink"):
                continue
            seat = {"span": [], "para": ptext.get(id(cur_para[0]), "")}
            live[el.get(W + "id") or ""] = seat
            marks.setdefault(name, []).append(seat)
        elif n == "bookmarkEnd":
            live.pop(el.get(W + "id") or "", None)
        elif n == "t":
            for seat in live.values():
                seat["span"].append(el.text or "")
    for seats in marks.values():
        for seat in seats:
            seat["span"] = "".join(seat["span"])

    rows = []
    for link in base.iter(W + "hyperlink"):
        anchor = link.get(W + "anchor") or ""
        if not anchor.startswith("_Toc"):
            continue
        # 하이퍼링크 안의 토큰 열 — 필드 상태를 링크 안에서 좇는다
        stack = []
        frag = [[]]
        mark = set()
        for el in link.iter():
            n = tn(el)
            if n == "fldChar":
                k = el.get(W + "fldCharType") or ""
                if k == "begin":
                    stack.append({"instr": "", "state": "pre"})
                elif k == "separate" and stack:
                    stack[-1]["state"] = "result"
                elif k == "end" and stack:
                    stack.pop()
            elif n == "instrText":
                if stack:
                    stack[-1]["instr"] += el.text or ""
            elif n == "tab":
                frag.append([])
            elif n == "t":
                if any(s["state"] == "result"
                       and "PAGEREF" in s["instr"].upper() for s in stack):
                    mark.add(len(frag) - 1)
                frag[-1].append(el.text or "")
        parts = ["".join(f) for f in frag]
        pidx = max(mark) if mark else None
        bodyf = [p for i, p in enumerate(parts) if i != pidx]
        page = parts[pidx].strip() if pidx is not None else ""
        while bodyf and not bodyf[-1].strip():
            bodyf.pop()
        if len(bodyf) >= 2:
            number, title, nparts = bodyf[0].strip(), \
                "".join(bodyf[1:]).strip(), len(bodyf)
        elif len(bodyf) == 1:
            number, title, nparts = "", bodyf[0].strip(), 1
        else:
            number, title, nparts = "", "", 0
        got = marks.get(anchor)
        span = got[0]["span"] if got else None
        if span is None:
            check = "확인 불가"
        elif tight(title) == tight(span):
            check = "가름 확인"
        elif tight(number + title) == tight(span):
            check = "번호가 본문 글자다"
        else:
            check = "어긋남"
        rows.append({"anchor": anchor, "number": number, "title": title,
                     "page": page, "parts": nparts, "check": check,
                     "span": span})
    return rows


def main(argv):
    with open(argv[1], encoding="utf-8") as fh:
        paths = [l.rstrip("\n") for l in fh if l.strip()]
    out = []
    broken = []
    for p in paths:
        try:
            rows = analyze(p)
        except Exception as exc:                        # noqa: BLE001
            broken.append((p, str(exc)))
            continue
        out.append({"docx": p, "rows": rows})
    sys.stdout.write(json.dumps({"docs": out, "broken": broken},
                                ensure_ascii=False, sort_keys=True,
                                indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
