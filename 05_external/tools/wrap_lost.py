# -*- coding: utf-8 -*-
"""**포장 원소** 안의 글자가 IR₀ 에 안 들어오는 자리. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/wrap_lost.py <경로...>

TOC-1 의 정렬 검사가 드러냈다 — XML 문단 열과 IR₀ 문단 열을 1:1 로 맞춘
뒤 글자를 견주면 **177짝이 다르다**. 그 까닭을 가른다.

`parse._inlines` 가 받는 문단 자식은 `w:r` · `w:hyperlink` · `m:oMath(Para)`
· `w:sdt` 뿐이다. 그 밖의 **포장 원소**(`w:ins` 변경 추적 삽입 ·
`w:smartTag` · `w:fldSimple` · `w:customXml` · `w:dir` · `w:bdo` ·
`w:ruby` · `w:moveTo`) 안의 런은 어느 분기에도 걸리지 않는다.

`F-6`(투명 포장 원소의 글자를 전사하지 못한다)이 이미 등록된 결함이고,
이 측정은 **지금 코퍼스에서의 규모와 원소별 내역**을 낸다.

## 세는 법

XML 쪽은 본문을 `w:p` · `w:tbl`(행→칸) · `w:sdt` 로만 내려가고
`w:txbxContent` 안으로는 들어가지 않는다 (TOC-1 과 같은 순회). IR₀ 쪽은
`walk.paragraphs` 에서 `origin == "textbox"` 를 뺀다. 길이가 다른 문서는
**정렬 실패**로 적고 셈에서 뺀다.

글자는 `w:t` 와 `w:tab` 만 센다 — `w:delText`(지워진 글자)와
`w:instrText`(필드 코드)는 **출력에 나가면 안 되는 글자**이므로 세지
않는다. 그래서 `w:del` 은 포장 목록에 있어도 손실로 세어지지 않는다.

## 세는 갈래 — **한 방향만** (AGENTS.md §6.6)

범위는 IR₀ 전사이고, 글자 차이를 `max(0, …)` 로 모으므로 **안 들어온 쪽만**
센다. 반대 방향(IR₀ 에 더 많은 글자)은 **0 으로 접힌다.**
"""
from __future__ import annotations

import collections
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                       # noqa: E402
from word2md.dla import walk                                    # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
MC = "{http://schemas.openxmlformats.org/markup-compatibility/2006}"
WRAP = ("ins", "smartTag", "fldSimple", "customXml", "dir", "bdo", "ruby",
        "moveTo", "moveFrom", "sdt", "hyperlink")


def flat(text):
    return " ".join((text or "").split())


def read(src, name):
    try:
        with zipfile.ZipFile(src) as zf:
            if name not in zf.namelist():
                return None
            return ET.fromstring(zf.read(name))
    except BaseException:                                       # noqa: BLE001
        return None


def inner(node):
    """`w:t`·`w:tab` 만. 상자 안은 빼고, `w:delText`·`w:instrText` 는 안 센다."""
    out = []
    for child in node:
        if child.tag == W + "txbxContent":
            continue
        if child.tag == W + "t":
            out.append(child.text or "")
        elif child.tag == W + "tab":
            out.append("\t")
        elif child.tag == W + "drawing":
            continue
        else:
            out.append(inner(child))
    return "".join(out)


def paras(node, out):
    """본문 문단을 순회 순서로. TOC-1 과 같은 길을 쓴다."""
    for child in node:
        tag = child.tag
        if tag == W + "p":
            out.append(child)
        elif tag == W + "tbl":
            for row in unwrap(child, "tr"):
                for cell in unwrap(row, "tc"):
                    paras(cell, out)
        elif tag == W + "sdt":
            got = child.find(W + "sdtContent")
            if got is not None:
                paras(got, out)
    return out


def unwrap(node, want):
    out = []
    for child in node:
        if child.tag == W + want:
            out.append(child)
        elif child.tag == W + "sdt":
            got = child.find(W + "sdtContent")
            if got is not None:
                out.extend(unwrap(got, want))
    return out


def main(argv) -> int:
    tally = collections.Counter()
    chars = collections.Counter()
    docs = collections.defaultdict(set)
    rows, bad = [], []
    hit_docs = set()
    for src in argv:
        root = read(src, "word/document.xml")
        if root is None:
            continue
        body = root.find(W + "body")
        if body is None:
            continue
        want = paras(body, [])
        name = os.path.basename(src)
        try:
            doc = parse.parse(src)
        except BaseException:                                   # noqa: BLE001
            bad.append((name, "읽기 실패"))
            continue
        sites = [s for s in walk.paragraphs(doc)
                 if s.para.origin != "textbox"]
        if len(sites) != len(want):
            bad.append((name, "정렬 실패 (XML %d · IR₀ %d)"
                        % (len(want), len(sites))))
            continue
        for site, el in zip(sites, want):
            here = flat(inner(el))
            mine = flat(site.text)
            if here == mine:
                continue
            tally["글자가 다른 문단"] += 1
            chars["글자 차이"] += max(0, len(here) - len(mine))
            hit_docs.add(name)
            blame = []
            for kind in WRAP:
                for node in el.iter(W + kind):
                    text = flat(inner(node))
                    if text and text not in mine:
                        blame.append(kind)
                        break
            for kind in blame or ["(가린 원소를 못 찾았다)"]:
                tally["원소 " + kind] += 1
                docs["원소 " + kind].add(name)
            if len(rows) < 12:
                rows.append((name, site.path, "·".join(blame) or "—",
                             mine[:34], here[:34]))
    print("## 규모")
    print("   글자가 다른 문단 **%d개** · 문서 **%d개** · 글자 차이 합 "
          "**%d자**" % (tally["글자가 다른 문단"], len(hit_docs),
                        chars["글자 차이"]))
    print()
    print("## 가린 원소별 (한 문단이 여럿에 걸릴 수 있다)")
    print("   %-34s %8s %8s" % ("원소", "문단", "문서"))
    for key in sorted(tally, key=lambda k: -tally[k]):
        if not key.startswith("원소 "):
            continue
        print("   %-34s %8d %8d" % (key[3:], tally[key], len(docs[key])))
    print()
    print("## 문서 목록 — **어떤 문서가 글자를 잃는가**")
    for name in sorted(hit_docs):
        print("   %s" % name)
    print()
    print("## 정렬·읽기 실패 (셈에서 뺀 문서) — **%d개**" % len(bad))
    for name, why in bad[:10]:
        print("   %-40s %s" % (name[:40], why))
    print()
    print("## 예시")
    print("   %-24s %-16s %-22s %-34s %s"
          % ("문서", "경로", "가린 원소", "IR₀ 글자", "원문 글자"))
    for one in rows:
        print("   %-24s %-16s %-22s %-34s %r"
              % (one[0][:24], one[1][:16], one[2][:22], one[3], one[4]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
