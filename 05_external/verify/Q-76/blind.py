# -*- coding: utf-8 -*-
"""남은 눈먼 자리를 센다 — `TOC` 필드 **밖**인데 목차 스타일(`TOC1`…`TOC9`)인
문단이 `_Toc` 아닌 앵커 하이퍼링크를 들고 있는가.

새 눈의 셋째 갈래(구역 밖 링크)는 아직 **`_Toc` 앞머리**로 고른다. 그 꼴이
아닌 '풀린 목차'(unlinked TOC)가 코퍼스에 있는가를 묻는다.
"""
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
TOC_STYLES = {("toc%d" % i) for i in range(1, 10)} | {"toc2a", "toc3a",
                                                      "tochead", "tocheading"}


def tn(el):
    t = el.tag
    return t[len(W):] if isinstance(t, str) and t.startswith(W) else t


def main(paths):
    print("| 문서 | 구역 밖 목차스타일 문단 | `_Toc` 링크 | `_Toc` 아닌 링크 |")
    tot_toc = tot_other = 0
    hits = 0
    for path in paths:
        try:
            with zipfile.ZipFile(path) as ar:
                if "word/document.xml" not in ar.namelist():
                    continue
                root = ET.fromstring(ar.read("word/document.xml"))
        except Exception:                               # noqa: BLE001
            continue
        body = root.find(W + "body")
        if body is None:
            continue
        parent = {}
        for el in body.iter():
            for ch in el:
                parent[id(ch)] = el

        def near(el, name):
            cur = parent.get(id(el))
            while cur is not None:
                if tn(cur) == name:
                    return cur
                cur = parent.get(id(cur))
            return None

        stack = []
        toc_links = other_links = styled = 0
        seen_para = set()
        for el in body.iter():
            n = tn(el)
            if n == "fldChar":
                k = el.get(W + "fldCharType") or ""
                if k == "begin":
                    stack.append({"instr": "", "state": "pre"})
                elif k == "separate" and stack:
                    stack[-1]["state"] = "result"
                elif k == "end" and stack:
                    stack.pop()
                continue
            if n == "instrText":
                if stack:
                    stack[-1]["instr"] += el.text or ""
                continue
            if n != "hyperlink":
                continue
            in_toc = any(s["state"] == "result"
                         and s["instr"].lstrip()[:3].upper() == "TOC"
                         for s in stack)
            if in_toc:
                continue
            p = near(el, "p")
            if p is None:
                continue
            ppr = p.find(W + "pPr")
            sid = ""
            if ppr is not None:
                ps = ppr.find(W + "pStyle")
                sid = (ps.get(W + "val") or "") if ps is not None else ""
            if sid.lower().replace(" ", "") not in TOC_STYLES:
                continue
            anc = el.get(W + "anchor") or ""
            if id(p) not in seen_para:
                seen_para.add(id(p))
                styled += 1
            if anc.startswith("_Toc"):
                toc_links += 1
            elif anc:
                other_links += 1
        if styled:
            hits += 1
            tot_toc += toc_links
            tot_other += other_links
            print("| %s | %d | %d | %d |" % (os.path.basename(path)[:34],
                                             styled, toc_links, other_links))
    print()
    print("문서 %d · 합: `_Toc` 링크 %d · `_Toc` **아닌** 링크 %d"
          % (hits, tot_toc, tot_other))


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        main([l.rstrip("\n") for l in fh if l.strip()])
