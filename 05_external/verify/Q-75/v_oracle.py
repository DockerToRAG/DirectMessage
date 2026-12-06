# -*- coding: utf-8 -*-
"""검증 전용 — 하이퍼링크 꼴 `TOC` 결과 캐시 오라클을 **내 코드로** 다시 낸다.

규칙 N(번호·제목·쪽 가름)과 규칙 C(가름을 **책갈피 구간 글자**로 확인)를
`q65_cache.py` 의 문장에서 다시 구현했다. 그 파일을 import 하지 않는다.
제품 라벨은 `v_dump.py` 의 TSV 에서 **책갈피 이름**으로 짝 맞춘다.

사다리로 찍는다 — 캐시 항목 → 번호 있음 → 번호∧가름확인 → 같다/다르다.
§6.6: 이 도구는 **출력 횟수를 세지 않는다**. 묻는 것은 값의 옳음 하나다 —
0번(손실)·1번·2번 이상(중복)의 칸은 이 도구에 **없다**.
"""
import argparse, zipfile, re, io, unicodedata, sys
import xml.etree.ElementTree as ET

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def norm(t):
    t = unicodedata.normalize("NFC", t)
    t = t.replace(" ", " ").replace("‑", "-")
    return " ".join(t.split())


def tight(t):
    return "".join(norm(t).split())


def spans(body):
    """`_Toc*` 책갈피 이름 → 구간 글자. 문서 차례로 한 번 훑는다."""
    open_by_id = {}
    acc = {}
    out = {}
    for node in body.iter():
        if node.tag == W + "bookmarkStart":
            bid = node.get(W + "id")
            name = node.get(W + "name") or ""
            open_by_id[bid] = name
            acc[name] = []
        elif node.tag == W + "bookmarkEnd":
            bid = node.get(W + "id")
            name = open_by_id.pop(bid, None)
            if name is not None:
                out[name] = "".join(acc.pop(name, []))
        elif node.tag == W + "t":
            for name in list(acc):
                acc[name].append(node.text or "")
        elif node.tag == W + "tab":
            for name in list(acc):
                acc[name].append(" ")
    for name, parts in acc.items():
        out.setdefault(name, "".join(parts))
    return out


def toc_links(body):
    """TOC 결과 구역 안의 `w:hyperlink` 를 문서 차례로 낸다."""
    out = []
    depth, state, instr, is_toc = 0, 0, "", False
    for node in body.iter():
        tag = node.tag
        if tag == W + "fldChar":
            v = node.get(W + "fldCharType")
            if v == "begin":
                depth += 1
                if depth == 1:
                    instr, state = "", 1
            elif v == "separate" and depth == 1:
                state = 2
            elif v == "end":
                if depth == 1:
                    state, is_toc = 0, False
                depth = max(0, depth - 1)
        elif tag == W + "instrText":
            if depth >= 1:
                instr += node.text or ""
                if depth == 1 and re.search(r"\bTOC\b", instr):
                    is_toc = True
        elif tag == W + "hyperlink":
            if state == 2 and is_toc:
                out.append(node)
    return out


def split_link(link):
    """규칙 N — `(번호, 제목)`. `PAGEREF` 결과가 든 조각이 쪽 조각이다."""
    stack = []
    rest, page = [], set()
    for node in link.iter():
        tag = node.tag
        if tag == W + "fldChar":
            v = node.get(W + "fldCharType", "")
            if v == "begin":
                stack.append(["", False])
            elif v == "separate" and stack:
                stack[-1][1] = True
            elif v == "end" and stack:
                stack.pop()
            continue
        if tag == W + "instrText":
            if stack:
                stack[-1][0] += node.text or ""
            continue
        in_pr = any(s[1] and "PAGEREF" in s[0].upper() for s in stack)
        if tag == W + "tab":
            rest.append("\t")
            continue
        if tag == W + "t":
            if in_pr:
                page.add(len(rest))
            rest.append(node.text or "")
    frag, mark = [[]], set()
    for i, v in enumerate(rest):
        if v == "\t":
            frag.append([])
            continue
        if i in page:
            mark.add(len(frag) - 1)
        frag[-1].append(v)
    parts = ["".join(one) for one in frag]
    pidx = max(mark) if mark else None
    bodyp = [p for i, p in enumerate(parts) if i != pidx]
    while bodyp and not bodyp[-1].strip():
        bodyp.pop()
    if len(bodyp) >= 2:
        return bodyp[0].strip(), "".join(bodyp[1:]).strip()
    return "", (bodyp[0].strip() if bodyp else "")


ap = argparse.ArgumentParser()
ap.add_argument("--rel", action="append", required=True)
ap.add_argument("--root", default="/Users/minssu_kim/Desktop/word2md")
ap.add_argument("--dump", action="append", required=True)
ap.add_argument("--show", action="store_true")
a = ap.parse_args()

labels = {}
for one in a.dump:
    name, path = one.split("=", 1)
    tbl = {}
    for line in io.open(path, encoding="utf-8"):
        f = line.rstrip("\n").split("\t")
        if f[0] != "L":
            continue
        for mk in f[6].split(","):
            if mk:
                tbl.setdefault(f[1], {})[mk] = f[3]
    labels[name] = tbl
names = [one.split("=", 1)[0] for one in a.dump]

tot = {n: [0, 0] for n in names}
grand = dict(items=0, numbered=0, oracle=0, typed=0, mismatch=0, ghost=0)
for rel in a.rel:
    z = zipfile.ZipFile(a.root + "/" + rel)
    body = ET.fromstring(z.read("word/document.xml")).find(W + "body")
    sp = spans(body)
    rows = []
    items = numbered = oracle = typed = mismatch = ghost = 0
    for link in toc_links(body):
        anchor = link.get(W + "anchor") or ""
        num, title = split_link(link)
        items += 1
        if num:
            numbered += 1
        if anchor not in sp:
            ghost += 1
            continue
        want = sp[anchor]
        if tight(title) == tight(want):
            check = "가름 확인"
        elif tight(num + title) == tight(want):
            check = "번호가 본문 글자다"
            typed += 1
            continue
        else:
            check = "어긋남"
            mismatch += 1
            continue
        if not num:
            continue
        oracle += 1
        rows.append((anchor, num, title))
    grand["items"] += items
    grand["numbered"] += numbered
    grand["oracle"] += oracle
    grand["typed"] += typed
    grand["mismatch"] += mismatch
    grand["ghost"] += ghost
    print("## %s" % rel.split("/")[-1])
    print("   캐시 항목 %d · 번호 있음 %d · **번호∧가름확인 %d** · "
          "번호가 본문 글자 %d · 어긋남 %d · 유령 %d"
          % (items, numbered, oracle, typed, mismatch, ghost))
    for n in names:
        same = diff = absent = 0
        bad = []
        for anchor, num, title in rows:
            got = labels[n].get(rel, {}).get(anchor)
            if got is None:
                absent += 1
                bad.append((anchor, num, "(라벨 없다)"))
            elif got == num:
                same += 1
            else:
                diff += 1
                bad.append((anchor, num, got))
        tot[n][0] += same
        tot[n][1] += oracle
        print("     %-6s 같다 %d / 분모 %d · 다르다 %d · 라벨 없음 %d"
              % (n, same, oracle, diff, absent))
        if a.show:
            for one in bad:
                print("         %s 캐시=%s 제품=%s" % one)
print()
print("사다리 — 캐시 항목 %d · 번호 있음 %d · **오라클로 쓸 수 있는 항목 %d** "
      "· 번호가 본문 글자 %d · 어긋남 %d · 유령 %d" % (
          grand["items"], grand["numbered"], grand["oracle"],
          grand["typed"], grand["mismatch"], grand["ghost"]))
for n in names:
    print("합 %-6s %d / %d" % (n, tot[n][0], tot[n][1]))
