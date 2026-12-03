# -*- coding: utf-8 -*-
"""③ 좁힌 측정 — 문단 직계의 **포장 원소** 안 글자가 IR₀ 에 닿는가.

`tdf81345.docx` 에서 상자 안 글자 60 자가 모자랐다. 블록은 전부 있고
문단 수도 28 = 28 로 같았다. 빠진 넷의 공통점은 문단의 **직계 자식**이
`w:smartTag` 라는 것이었다.

`parse._inlines` 가 아는 자식은 여덟이다.

    w:r · w:hyperlink · m:oMathPara · m:oMath · w:sdt
    w:bookmarkStart · w:bookmarkEnd · w:fldSimple

그 밖의 자식은 **조용히 버려진다**. `w:fldSimple` 도 같은 꼴로 빠져 있다가
뒤에 채웠다 (주석에 적혀 있다). 그래서 "모르는 자식" 을 전수로 센다.
목록을 손으로 적지 않고 **제품이 아는 집합의 여집합**으로 잡는다 — 분기가
하나 늘면 측정도 따라 줄어든다.

    ① XML      문단 직계 자식 가운데 `_inlines` 가 모르는 태그
    ② 글자      그 가지 아래 `w:t`
    ③ IR₀      같은 문단의 `ir0` 글자에 그 글자가 들어 있는가

`w:pPr` 과 글자를 담지 못하는 표식(`w:proofErr` 등)은 분모에서 뺀다 —
버려도 글자를 잃지 않는다.

## F-6 과의 분모 차이

`wrap_lost.py` 는 문단별 글자 수 **차이**를 더해 2,607 자를 냈고 본문만
순회했다. 이것은 포장 원소 **안의 글자**를 더하고 **파트와 용어집까지**
읽는다. 두 수는 같은 것을 센 값이 아니다.

    python3 -I 05_external/tools/t3_wrap.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                              # noqa: E402

W = parse.W
V = "{urn:schemas-microsoft-com:vml}"
_SPACE = re.compile(r"\s+")

# 제품이 아는 문단 자식. `parse._inlines` 의 분기와 `_paragraph` 의 `w:pPr`
# `w:ins`·`w:moveTo` 는 D-81 로 통과시킨다 (2026-12-03). `w:del`·
# `w:moveFrom` 은 **일부러 빼 둔다** — "모든 변경 수락" 기준에서 최종본에
# 없는 글자이고, 측정이 그 둘을 계속 세는 것이 정책 확인이다
KNOWN = frozenset((
    W + "r", W + "hyperlink", W + "sdt", W + "bookmarkStart",
    W + "bookmarkEnd", W + "fldSimple", W + "pPr",
    W + "ins", W + "moveTo",
    "{http://schemas.openxmlformats.org/officeDocument/2006/math}oMathPara",
    "{http://schemas.openxmlformats.org/officeDocument/2006/math}oMath",
))


def squash(text):
    return _SPACE.sub("", (text or "").replace(" ", " "))


def text_of(node):
    return "".join(one.text or "" for one in node.iter(W + "t"))


def place(stack, part):
    """문단이 놓인 자리. 파트가 본문이 아니면 파트로 가린다."""
    base = os.path.basename(part)
    if part.startswith("word/glossary/"):
        return "용어집"
    if base.startswith(("header", "footer")):
        return "머리꼬리"
    if base.startswith(("footnote", "endnote")):
        return "각주"
    tags = {one.tag for one in stack}
    if V + "textbox" in tags or W + "txbxContent" in tags:
        return "글상자"
    if W + "tbl" in tags:
        return "표 칸"
    return "본문"


def ir_texts(path):
    """IR₀ 의 모든 문단 글자 (본문 · 표 칸 · 글상자 · 파트 · 각주)."""
    doc = parse.parse(path)
    out = []

    def walk(blocks):
        for one in blocks:
            if isinstance(one, ir0.Paragraph):
                out.append(squash(one.text))
            elif isinstance(one, ir0.Table):
                for row in one.rows:
                    for cell in row.cells:
                        walk(cell.blocks)
            elif isinstance(one, ir0.Sdt):
                walk(one.blocks)

    walk(doc.body)
    for part in doc.parts:
        walk(part.blocks)
        for note in part.notes:
            walk(note.blocks)
    return out


def measure(path):
    """한 문서. `(태그 → 집계, 예시 목록)`."""
    try:
        got = ir_texts(path)
    except Exception as why:                                # noqa: BLE001
        return None, None, "%s: %s" % (type(why).__name__, why)
    pool = collections.Counter(got)

    tally = collections.defaultdict(collections.Counter)
    cases = []
    with zipfile.ZipFile(path) as box:
        names = sorted(n for n in box.namelist()
                       if n.startswith("word/") and n.endswith(".xml")
                       and (n in ("word/document.xml",
                                   "word/glossary/document.xml")
                            or os.path.basename(n).startswith(
                                ("header", "footer", "footnotes",
                                 "endnotes"))))
        for name in names:
            root = ET.fromstring(box.read(name))
            stack = []
            for event, node in ET.iterparse(
                    __import__("io").BytesIO(box.read(name)),
                    events=("start", "end")):
                if event == "start":
                    stack.append(node)
                    continue
                stack.pop()
                if node.tag != W + "p":
                    continue
                odd = [one for one in node if one.tag not in KNOWN]
                carry = [one for one in odd if text_of(one)]
                if not carry:
                    continue
                whole = squash(text_of(node))
                here = place(stack, name)
                reached = pool.get(whole, 0) > 0
                for one in carry:
                    tag = one.tag.split("}")[-1]
                    tally[tag]["건수"] += 1
                    tally[tag]["글자"] += len(squash(text_of(one)))
                    tally[tag][here] += 1
                    if not reached:
                        tally[tag]["IR₀ 없음"] += 1
                        tally[tag]["없는 글자"] += len(squash(text_of(one)))
                if not reached:
                    cases.append((sorted({one.tag.split("}")[-1]
                                          for one in carry}),
                                  here, name, whole[:70]))
    return tally, cases, None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--cases", type=int, default=3)
    args = ap.parse_args()

    total = collections.defaultdict(collections.Counter)
    docs = collections.defaultdict(set)
    shown = collections.defaultdict(list)
    bad = []
    for path in sorted(args.docs):
        tally, cases, why = measure(path)
        if why is not None:
            bad.append((path, why))
            continue
        for tag, counts in tally.items():
            total[tag].update(counts)
            docs[tag].add(path)
        for tags, here, part, text in cases:
            key = ",".join(tags)
            if len(shown[key]) < args.cases:
                shown[key].append((os.path.basename(path), here, part, text))

    print("# T-3 · 문단 직계의 모르는 자식")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("`parse._inlines` 가 아는 자식 %d종의 **여집합**이고, 그 가지에"
          " `w:t` 가 있는 것만 센다." % len(KNOWN))
    print()
    cols = ("본문", "표 칸", "글상자", "머리꼬리", "각주", "용어집")
    print("%-14s %7s %6s %8s %8s   %s"
          % ("태그", "건수", "문서", "글자", "IR₀없음",
             " ".join("%6s" % one for one in cols)))
    rows = sorted(total.items(), key=lambda kv: -kv[1]["글자"])
    for tag, counts in rows:
        print("%-14s %7d %6d %8d %8d   %s"
              % (tag, counts["건수"], len(docs[tag]), counts["글자"],
                 counts["없는 글자"],
                 " ".join("%6d" % counts[one] for one in cols)))
    print()
    print("## IR₀ 에 닿지 않은 문단 — 예시")
    print()
    for key in sorted(shown):
        print("### %s" % key)
        for name, here, part, text in shown[key]:
            print("   %-34s %-6s %-26s %r"
                  % (name[:34], here, os.path.basename(part), text))
        print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))


if __name__ == "__main__":
    main()
