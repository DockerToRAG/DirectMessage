# -*- coding: utf-8 -*-
"""쪽 라벨 — **단조성 · I3-P · 마지막 절 제외**.

## 왜 원문을 다시 읽는가

기댓값을 제품 코드에서 유도하면 상수를 바꿔도 기대가 같이 바뀌어 변이를
잡지 못한다 (AGENTS.md §6.5). 그래서 이 검사는 `w:sectPr` 과
`w:lastRenderedPageBreak` 를 **원문 XML 에서 독립으로** 센다.

## 보는 것 넷

    ① 마지막 절 제외   `Section.at == -1` 이 만든 경계 수 == 0
    ② 경계를 만든 절    열거값별로 원문과 대조
    ③ 쪽 단조성        문서 순서로 π₀·π₁ 이 감소하지 않는다
    ④ I3-P            B₀ ⊆ B₁ — **추론은 더하기만 한다** (D-36)
    ⑤ 판정            provenance 가 세 갈래뿐이고 캐시 유무와 맞는가

### ① 이 왜 필요한가 — 실측

본문 끝 `sectPr` 은 **뒤에 내용이 없으므로** 쪽 경계가 아니다. 그런데
0 단계가 센 `w:type 선언 없음 416` 에 **마지막 절이 275 개(66.1%)**
들어 있다. 그것을 `nextPage` 로 때리면 **307 문서 전부가 쪽 하나씩
과다**해진다.

`끝 · nextPage` 5 건이 특히 함정이다 — 선언이 **명시적으로** 있는데도
경계가 아니다.

### ③ 이 허용하는 것

블록 안에 경계가 여럿이면 번호가 **건너뛴다** (`[Page_3]` → `[Page_6]`).
감소만 막는다.

    PYTHONPATH=03_src python3 04_check/pages.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                            # noqa: E402
from word2md.dla import pipeline                     # noqa: E402

W = parse.W

# 쪽을 나누지 않는 절 종류. `continuous` 는 같은 쪽에서 이어진다
NO_BREAK = ("continuous",)


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def source(path):
    """원문에서 **독립으로** 센다. `parse.py` 를 쓰지 않는다."""
    out = {"부착": {}, "끝": {}, "캐시": 0, "br": 0, "before": 0}
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    body = root.find(W + "body")
    if body is None:
        return out

    def kind_of(node):
        found = node.find(W + "type")
        return (found.get(W + "val", "nextPage") if found is not None
                else "nextPage")

    for child in body:
        if child.tag == W + "sectPr":
            key = kind_of(child)
            out["끝"][key] = out["끝"].get(key, 0) + 1
    for para in body.iter(W + "p"):
        props = para.find(W + "pPr")
        if props is None:
            continue
        for node in props.findall(W + "sectPr"):
            key = kind_of(node)
            out["부착"][key] = out["부착"].get(key, 0) + 1
        if props.find(W + "pageBreakBefore") is not None:
            out["before"] += 1
    out["캐시"] = len(list(root.iter(W + "lastRenderedPageBreak")))
    out["br"] = sum(1 for node in root.iter(W + "br")
                    if node.get(W + "type") == "page")
    # 경계를 만드는 절 = 부착 ∧ 종류가 나누는 것
    out["절경계"] = sum(n for k, n in out["부착"].items() if k not in NO_BREAK)
    return out


def check(case: str, path: str, bad: list) -> None:
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    want = source(path)
    marks = tuple(getattr(labels, "pages0", ()) or ())
    bounds = tuple(getattr(labels, "bounds0", ()) or ())

    # ① 마지막 절이 만든 경계
    tail = sum(1 for b in bounds if b.evidence.startswith("sectPr@-1"))
    if tail:
        bad.append("%s — 본문 끝 sectPr 이 경계 %d개를 만들었다" % (case, tail))

    # ② 경계를 만든 절의 수 (열거값별)
    by_kind = {}
    for b in bounds:
        if not b.evidence.startswith("sectPr"):
            continue
        key = b.evidence.split()[-1]
        by_kind[key] = by_kind.get(key, 0) + 1
    for key, n in sorted(want["부착"].items()):
        got = by_kind.get(key, 0)
        expect = 0 if key in NO_BREAK else n
        if got != expect:
            bad.append("%s — 절 `%s` 경계 원문 %d / P₀ %d"
                       % (case, key, expect, got))

    # ③ 쪽 단조성 — **π₀ 와 π₁ 둘 다** 본다
    for tag, stream in (("π₀", marks),
                        ("π₁", tuple(getattr(labels, "pages1", ()) or ()))):
        prev = 0
        for item in stream:
            if item.page < prev:
                bad.append("%s — %s 가 줄어든다 %s 에서 %d → %d"
                           % (case, tag, item.path, prev, item.page))
            if item.span[0] > item.span[1]:
                bad.append("%s — %s 의 span 이 거꾸로다 %s %s"
                           % (case, tag, item.path, item.span))
            prev = item.page

    # ④ I3-P — `B₀ ⊆ B₁`. **추론은 더하기만 한다** (D-36)
    later = tuple(getattr(labels, "bounds1", ()) or ())
    key0 = {(b.block, b.inside) for b in bounds}
    key1 = {(b.block, b.inside) for b in later}
    if not later:
        bad.append("%s — `bounds1` 이 비었다. `P₁` 이 돌지 않았다" % case)
    elif not key0 <= key1:
        bad.append("%s — **I3-P 위반** B₀ ⊄ B₁ · 사라진 경계 %s"
                   % (case, sorted(key0 - key1)[:3]))

    # ⑤ 판정은 세 갈래뿐이다
    told = getattr(labels, "verdict", None)
    if told is None:
        bad.append("%s — `verdict` 가 없다" % case)
    elif told.provenance not in ("cached", "cached_low", "estimated"):
        bad.append("%s — 모르는 provenance `%s`" % (case, told.provenance))
    elif bool(told.cached) != (told.provenance != "estimated"):
        bad.append("%s — provenance `%s` 인데 캐시 경계가 %d개다"
                   % (case, told.provenance, told.cached))

    print("%-24s 경계 %3d→%3d (절 %d · 캐시 %2d · br %d)  쪽 %2d→%2d  "
          "%-10s ce=%.3f tau=%.3f"
          % (case[:24], len(bounds), len(later), want["절경계"],
             want["캐시"], want["br"],
             max((m.page for m in marks), default=0),
             told.pages if told else 0,
             told.provenance if told else "-",
             told.ce if told else 0.0, told.tau if told else 0.0))


def main(argv=()) -> int:
    bad: list = []
    print("%-28s %s" % ("문서", "경계 구성"))
    print("-" * 92)
    found = _docs()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        check(case, path, bad)
    print()
    if not bad:
        print("문서 %d개 · 어긋남 0건" % len(found))
        return 0
    print("── 어긋남 ──")
    for line in bad:
        print("   %s" % line)
    print()
    print("어긋남 %d건" % len(bad))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
