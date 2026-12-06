# -*- coding: utf-8 -*-
"""검증 전용 — `TOC` 결과 캐시의 앞머리 번호와 **제품 라벨**을 앵커로 짝 맞춘다.

캐시는 `v_toccache.py` 와 같은 원문 직독(제품 없음)이고, 제품 라벨은
`v_dump.py` 가 쏟은 TSV 에서 읽는다 (**책갈피 이름**으로 짝 맞춘다).
작업자 도구를 쓰지 않는다.
"""
import argparse, zipfile, re, io, sys
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
NUM = re.compile(r"^\s*([0-9]+(?:\.[0-9]+)*|\([0-9a-z]+\))\s*(?=\t|\s|$)")

ap = argparse.ArgumentParser()
ap.add_argument("--docx", required=True)
ap.add_argument("--rel", required=True, help="목록에 적힌 상대 경로")
ap.add_argument("--dump", action="append", required=True, help="이름=TSV")
a = ap.parse_args()

# ---- 캐시 직독 ----
z = zipfile.ZipFile(a.docx)
body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
paras = [p for p in body.iter(W + "p")]

def flat(p):
    for n in p.iter():
        if n.tag == W + "fldChar":
            yield ("fld", n.get(W + "fldCharType"))
        elif n.tag == W + "instrText":
            yield ("instr", n.text or "")
        elif n.tag == W + "t":
            yield ("t", n.text or "")
        elif n.tag == W + "tab":
            yield ("t", "\t")
        elif n.tag == W + "hyperlink":
            yield ("anchor", n.get(W + "anchor") or "")

depth, state, instr, is_toc = 0, 0, "", False
cache = {}      # 앵커 -> 캐시 번호
nonum = 0
for pi, p in enumerate(paras):
    parts, anc = [], []
    for kind, val in flat(p):
        if kind == "fld":
            if val == "begin":
                depth += 1
                if depth == 1:
                    instr, state = "", 1
            elif val == "separate" and depth == 1:
                state = 2
            elif val == "end":
                if depth == 1:
                    state, is_toc = 0, False
                depth = max(0, depth - 1)
        elif kind == "instr" and depth >= 1:
            instr += val
            if depth == 1 and re.search(r"\bTOC\b", instr):
                is_toc = True
            if state == 2 and is_toc:
                anc += re.findall(r"PAGEREF\s+(\S+)", val)
        elif kind == "t" and state == 2 and is_toc:
            parts.append(val)
        elif kind == "anchor" and state == 2 and is_toc:
            anc.append(val)
    text = "".join(parts)
    if not text:
        continue
    m = NUM.match(text)
    if not m:
        nonum += 1
        continue
    for one in anc[:1]:
        cache[one] = m.group(1)

print("캐시: 번호 있는 항목 %d · 번호 없는 항목 %d" % (len(cache), nonum))

# ---- 제품 라벨 ----
for one in a.dump:
    name, path = one.split("=", 1)
    lab = {}
    for line in io.open(path, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] != "L" or f[1] != a.rel:
            continue
        for mk in f[6].split(","):
            if mk:
                lab[mk] = (f[3], f[2])
    same = diff = absent = 0
    rows = []
    for anchor, want in sorted(cache.items()):
        if anchor not in lab:
            absent += 1
            rows.append((anchor, want, "(라벨 없다)", "없다"))
            continue
        got = lab[anchor][0]
        if got == want:
            same += 1
        else:
            diff += 1
            rows.append((anchor, want, got, "다르다"))
    print("  %-6s 같다 %d · 다르다 %d · 라벨 없는 앵커 %d (분모 %d)"
          % (name, same, diff, absent, len(cache)))
    for r in rows:
        print("      %s 캐시=%s 제품=%s %s" % r)
