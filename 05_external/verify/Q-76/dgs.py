# -*- coding: utf-8 -*-
"""결과 구역 **밖**의 `_Toc` 하이퍼링크가 어떤 자리에 있는가 — 원문 직독."""
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def tn(el):
    t = el.tag
    return t[len(W):] if isinstance(t, str) and t.startswith(W) else t


path = sys.argv[1]
with zipfile.ZipFile(path) as ar:
    root = ET.fromstring(ar.read("word/document.xml"))
body = root.find(W + "body")
parent = {}
for el in body.iter():
    for ch in el:
        parent[id(ch)] = el


def anc(el):
    cur = parent.get(id(el))
    while cur is not None:
        yield cur
        cur = parent.get(id(cur))


def near(el, name):
    for a in anc(el):
        if tn(a) == name:
            return a
    return None


def ptext(p):
    return "".join(t.text or "" for t in p.iter(W + "t")) if p is not None else ""


def pstyle(p):
    if p is None:
        return ""
    ppr = p.find(W + "pPr")
    if ppr is None:
        return ""
    ps = ppr.find(W + "pStyle")
    return ps.get(W + "val") if ps is not None else ""


stack = []
order = 0
paras = {}
rows = []
for el in body.iter():
    n = tn(el)
    if n == "p":
        order += 1
        paras[id(el)] = order
        continue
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
    if n == "hyperlink":
        a = el.get(W + "anchor") or ""
        in_toc = any(s["state"] == "result"
                     and s["instr"].lstrip()[:3].upper() == "TOC"
                     for s in stack)
        if a.startswith("_Toc") and not in_toc:
            p = near(el, "p")
            rows.append((paras.get(id(p), 0), a, pstyle(p),
                         ptext(p)[:70], len(stack),
                         str([s["instr"][:30] for s in stack])))
print("결과 구역 밖 `_Toc` 하이퍼링크 %d개" % len(rows))
print("| 문단순서 | 앵커 | 스타일 | 문단 글자 | 열린 필드 수 | 열린 지시 |")
for r in rows:
    print("| %d | %s | %s | %r | %d | %s |" % r)
print()
seen = {}
for r in rows:
    seen[r[2]] = seen.get(r[2], 0) + 1
print("스타일 분포:", seen)
by_para = {}
for r in rows:
    by_para[r[0]] = by_para.get(r[0], 0) + 1
print("한 문단에 링크가 둘 이상인 문단 수:",
      len([k for k, v in by_para.items() if v > 1]),
      "· 서로 다른 문단 수:", len(by_para))
