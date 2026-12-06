# -*- coding: utf-8 -*-
"""한 문단에 결과 구역 하이퍼링크가 **둘 이상**인 자리를 원문에서 꺼낸다."""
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


def near(el, name):
    cur = parent.get(id(el))
    while cur is not None:
        if tn(cur) == name:
            return cur
        cur = parent.get(id(cur))
    return None


stack = []
order = 0
porder = {}
per_para = {}
for el in body.iter():
    n = tn(el)
    if n == "p":
        order += 1
        porder[id(el)] = order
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
    in_toc = any(s["state"] == "result"
                 and s["instr"].lstrip()[:3].upper() == "TOC" for s in stack)
    if n == "hyperlink" and in_toc:
        p = near(el, "p")
        if p is not None:
            seat = per_para.setdefault(id(p), {"p": p, "anchors": [],
                                               "order": porder.get(id(p), 0)})
            seat["anchors"].append(el.get(W + "anchor") or "")

print("결과 구역 하이퍼링크를 가진 문단 %d" % len(per_para))
multi = [s for s in per_para.values() if len(s["anchors"]) > 1]
print("한 문단에 링크가 둘 이상 — %d 문단" % len(multi))
for s in sorted(multi, key=lambda x: x["order"]):
    xmltext = ET.tostring(s["p"], encoding="unicode")
    runs = []
    for t in s["p"].iter(W + "t"):
        runs.append(t.text or "")
    print()
    print("문단 %d · 앵커 %s" % (s["order"], s["anchors"]))
    print("  글자 조각: %r" % (runs,))
    print("  탭 수: %d" % len(list(s["p"].iter(W + "tab"))))
    print("  XML 길이 %d · 앞머리: %s" % (len(xmltext), xmltext[:260]))
