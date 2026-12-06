# -*- coding: utf-8 -*-
"""검증 전용 — `TOC` **결과 캐시**를 원문에서 직독한다 (하이퍼링크 꼴 · 런 꼴 모두).

제품을 import 하지 않는다. `w:fldChar`(begin/separate/end) 와 `w:instrText`
만으로 필드 구간을 잡고, **결과 구역**(separate…end) 안의 문단마다
  · 평문
  · 그 문단의 `PAGEREF _Toc…` 또는 `w:hyperlink/@w:anchor` 앵커
를 모은다. 앞머리 번호는 **첫 탭 앞**이나 공백 앞의 글자에서 뗀다.
"""
import argparse, zipfile, re, io
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

ap = argparse.ArgumentParser()
ap.add_argument("--docx", required=True)
ap.add_argument("--dump-anchors", action="store_true")
a = ap.parse_args()

z = zipfile.ZipFile(a.docx)
doc = ET.fromstring(z.read("word/document.xml"))
body = doc.find(W + "body")

# 문서 전체를 **런 단위로 평탄화**해 필드 상태를 따라간다
# 상태: 0 밖 · 1 지시(instr) · 2 결과
events = []   # (para_index, kind, payload)
paras = [p for p in body.iter(W + "p")]

def runs_of(p):
    """문단 안의 런과 필드 글자를 **문서 차례대로** 낸다."""
    out = []
    for node in p.iter():
        if node.tag == W + "fldChar":
            out.append(("fld", node.get(W + "fldCharType")))
        elif node.tag == W + "instrText":
            out.append(("instr", node.text or ""))
        elif node.tag == W + "t":
            out.append(("t", node.text or ""))
        elif node.tag == W + "tab":
            out.append(("t", "\t"))
        elif node.tag == W + "hyperlink":
            out.append(("anchor", node.get(W + "anchor") or ""))
    return out

state = 0
depth = 0
instr = ""
cur_instr_is_toc = False
toc_instrs = []
entries = []          # (toc번호, 문단차례, 평문, 앵커들)
toc_no = 0
pending = None
all_instr = []

for pi, p in enumerate(paras):
    text_parts = []
    anchors = []
    for kind, val in runs_of(p):
        if kind == "fld":
            if val == "begin":
                depth += 1
                if depth == 1:
                    instr = ""
                    state = 1
            elif val == "separate":
                if depth == 1:
                    state = 2
            elif val == "end":
                if depth == 1:
                    state = 0
                    cur_instr_is_toc = False
                depth = max(0, depth - 1)
        elif kind == "instr":
            if depth >= 1:
                instr += val
                all_instr.append(val)
                if depth == 1 and re.search(r"\bTOC\b", instr):
                    cur_instr_is_toc = True
                    if instr.strip() not in toc_instrs:
                        pass
        elif kind == "t":
            if state == 2 and cur_instr_is_toc:
                text_parts.append(val)
        elif kind == "anchor":
            if state == 2 and cur_instr_is_toc:
                anchors.append(val)
    if text_parts:
        toc_no += 1
        entries.append((toc_no, pi, "".join(text_parts), anchors))
    if cur_instr_is_toc and instr.strip() and instr.strip() not in toc_instrs:
        toc_instrs.append(instr.strip())

# PAGEREF 앵커를 문단마다 다시 모은다 (런 꼴은 hyperlink 가 없다)
pageref = {}
for pi, p in enumerate(paras):
    txt = "".join(n.text or "" for n in p.iter(W + "instrText"))
    m = re.findall(r"PAGEREF\s+(\S+)", txt)
    if m:
        pageref[pi] = m

print("== TOC 지시 ==")
for one in toc_instrs:
    print("  %r" % one)
print("instrText 조각 수 %d" % len(all_instr))
print()
print("== 결과 구역 문단 %d개 ==" % len(entries))
NUM = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)*|\([0-9a-z]+\))\s*(?=\t|\s|$)")
withnum = 0
for no, pi, text, anchors in entries:
    anc = anchors or pageref.get(pi, [])
    m = NUM.match(text)
    if m:
        withnum += 1
    print("  %2d body-para[%d] num=%-6s anchor=%-18s %r"
          % (no, pi, m.group(1) if m else "-",
             ",".join(anc) if anc else "-", text[:70]))
print()
print("결과 구역 문단 %d · 앵커 있는 문단 %d · 앞머리 번호 있는 문단 %d"
      % (len(entries), sum(1 for n, pi, t, ac in entries if (ac or pageref.get(pi))), withnum))
