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

import collections
import dataclasses
import glob
import re
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                            # noqa: E402
from word2md.__main__ import convert                 # noqa: E402
from word2md import materialize                      # noqa: E402
from word2md.dla import pages as _pages              # noqa: E402
from word2md.dla import pipeline, refined            # noqa: E402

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


# `Boundary.evidence` 의 원천 구분자. `pages._bounds` 가
# `" + ".join(sorted(...))` 로 **묶음을 한 줄에 적는다** — 글자로 적는다
EVIDENCE_JOIN = " + "


def _sources(bound) -> list:
    """경계 하나의 원천들. **묶음을 쪼갠다.**

    전에는 `evidence.startswith("sectPr")` 로 봤다. 묶음이 생기면
    `sorted()` 가 `sectPr` 를 뒤로 밀어 `page_marks[0] + sectPr@2
    nextPage` 가 되고 그 검사가 **절 경계를 통째로 놓쳤다** — 실측
    `tdf81345` 에서 경계는 올바르게 있는데 "원문 1 / P₀ 0" 으로 나왔고
    F-38 로 **제품 결함으로 잘못 등록했다.**
    """
    return bound.evidence.split(EVIDENCE_JOIN)


def check(case: str, path: str, bad: list) -> None:
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    want = source(path)
    marks = tuple(getattr(labels, "pages0", ()) or ())
    bounds = tuple(getattr(labels, "bounds0", ()) or ())

    # ① 마지막 절이 만든 경계
    tail = sum(1 for b in bounds for piece in _sources(b)
               if piece.startswith("sectPr@-1"))
    if tail:
        bad.append("%s — 본문 끝 sectPr 이 경계 %d개를 만들었다" % (case, tail))

    # ② 경계를 만든 절의 수 (열거값별)
    by_kind = {}
    for b in bounds:
        for piece in _sources(b):
            if not piece.startswith("sectPr"):
                continue
            key = piece.split()[-1]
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
    if not ran(labels):
        bad.append("%s — `P₁` 이 돌지 않았다 (`dump` 에 `P1 ` 줄이 없다)"
                   % case)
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


def ran(labels) -> bool:
    """`P₁` 이 돌았는가. **명시적 신호**로 본다 — `dump` 의 `P1 ` 줄이다.

    전에는 `bounds1` 이 비었는지로 봤다. 그것은 **대리 신호였고 틀렸다**
    (`05_external/DEFECTS.md` **F-24**) — 쪽이 하나인 문서는 경계가 0개이고
    `B₁ = ∅` 이 **정답**이다. `I3-P`(∅ ⊆ ∅)도 성립한다. 실측:
    `이력서_작성본.docx` 가 이 대리 신호로 실패했다.

    `dump` 는 `verdict` 가 있을 때만 `P1 ` 줄을 쓴다 (`pipeline.py:272-277`).
    그래서 이 신호는 **산출물의 유무**를 보지 않고 **패스의 실행**을 본다.
    """
    for line in pipeline.dump(labels).split("\n"):
        if line.startswith("P1 "):
            return True
    return False


def probe(bad: list) -> None:
    """`ran()` 이 **꺼진 `P₁` 을 실제로 잡는가.**

    대리 신호를 고치면서 "이제 뭘 봐도 통과" 가 되지 않았음을 보여야 한다
    (AGENTS.md §6.5 — 기대값 완화 금지). `verdict` 를 지운 라벨을 만들어
    `ran()` 이 거짓을 내는지 본다.
    """
    path = os.path.join(ROOT, "00_test", "L2_math_spec.docx")
    if not os.path.exists(path):
        bad.append("탐침 — `L2_math_spec.docx` 가 없다")
        return
    labels = pipeline.run(parse.parse(path))
    if not ran(labels):
        bad.append("탐침 — `P₁` 이 돌았는데 `ran()` 이 거짓이다")
    off = dataclasses.replace(labels, verdict=None)
    if ran(off):
        bad.append("탐침 — `P₁` 을 끈 라벨인데 `ran()` 이 참이다")
    # 경계가 0개인 것만으로는 실패하지 않아야 한다 (F-24)
    empty = dataclasses.replace(labels, bounds1=(), pages1=())
    if not ran(empty):
        bad.append("탐침 — `bounds1` 이 비었다고 `ran()` 이 거짓이 된다"
                   " (F-24 가 되살아났다)")


def witness(bad: list) -> None:
    """합성 증인 — **기댓값을 글자로 적는다** (F-28 · D-54 · §6.5).

        ① 1~2쪽에 걸친 문단 다음에 2쪽에서 시작하는 블록
           →  그 블록이 `page=2` 를 받는다
        ② 3~5쪽에 걸친 표 다음에 5쪽에서 시작하는 블록
           →  그 블록이 `page=5` 를 받고 **`page=4` 는 아무도 받지 않는다**

    ② 가 D-35 의 "블록 안에서만 지나간 쪽은 건너뛴다" 다.
    """
    def run(rows):
        nodes = tuple(refined.Node(path=p, tag=t) for p, t, _, _ in rows)
        pages = tuple(_pages.PageLabel(path=p, page=n, span=s,
                                       source="cached")
                      for p, _, n, s in rows)
        done = materialize._carry_pages(nodes, pages)
        return {node.path: dict(node.attrs) for node in done}

    got = run((("body[0]", "text", 1, (1, 2)),
               ("body[1]", "text", 2, (2, 2))))
    if got["body[1]"].get("page") != "2":
        bad.append("증인① — 2쪽을 여는 블록이 page=%r 다 (기대 '2')."
                   " **`span[1]` 로 올리면 여기서 깨진다**"
                   % got["body[1]"].get("page"))
    if got["body[0]"].get("page_span") != "1-2":
        bad.append("증인① — 걸친 블록의 page_span 이 %r 다 (기대 '1-2')"
                   % got["body[0]"].get("page_span"))

    got = run((("body[0]", "table", 3, (3, 5)),
               ("body[1]", "text", 5, (5, 5))))
    if got["body[1]"].get("page") != "5":
        bad.append("증인② — 5쪽을 여는 블록이 page=%r 다 (기대 '5')"
                   % got["body[1]"].get("page"))
    if "4" in {v.get("page") for v in got.values()}:
        bad.append("증인② — 아무 블록도 시작하지 않는 4쪽에 표식이 붙었다")
    if got["body[0]"].get("page_span") != "3-5":
        bad.append("증인② — 걸친 표의 page_span 이 %r 다 (기대 '3-5')"
                   % got["body[0]"].get("page_span"))


def marks(case: str, path: str, bad: list) -> None:
    """**쪽 표지 완전성** (F-28 · D-54).

        ① 출력의 `[Page_n]` 은 **오름차순**이다
        ② 쪽마다 **한 번만** 나온다
        ③ **어떤 블록이 시작하는 쪽은 모두** 표지를 가진다

    블록 **안에서만** 지나간 쪽은 빠져도 된다 — 그 쪽에서 시작하는 블록이
    없기 때문이다 (D-35 의 번호 건너뜀).

    ③ 의 기댓값은 `pages1` 의 **`page`** 로 센다. 제품의 `_carry_pages` 가
    쓰는 `span[1]` 을 쓰지 않는다 — 그러면 결함을 그대로 베낀다 (§6.5).
    """
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    if not labels.pages1:
        return
    text, _ = convert(path)
    got = [int(m.group(1)) for m in
           re.finditer(r"^\[Page_(\d+)\]$", text, re.M)]

    for index in range(1, len(got)):
        if got[index] <= got[index - 1]:
            bad.append("%s — 표지가 오름차순이 아니다 … %d → %d"
                       % (case, got[index - 1], got[index]))
    repeat = [n for n, count in collections.Counter(got).items() if count > 1]
    if repeat:
        bad.append("%s — 표지가 두 번 이상 나온 쪽 %s" % (case, sorted(repeat)))

    want, previous = [], 0
    for label in labels.pages1:
        if label.page > previous:
            want.append(label.page)
        previous = max(previous, label.page)
    missing = [n for n in want if n not in set(got)]
    if missing:
        bad.append("%s — **시작하는 블록이 있는데 표지가 없는 쪽 %s** "
                   "(출력 %s · 기대 %s)"
                   % (case, missing, got[:8], want[:8]))
    extra = [n for n in got if n not in set(want)]
    if extra:
        bad.append("%s — 시작하는 블록이 없는데 표지가 있는 쪽 %s"
                   % (case, extra))


def main(argv=()) -> int:
    bad: list = []
    print("%-28s %s" % ("문서", "경계 구성"))
    print("-" * 92)
    found = _docs()
    probe(bad)
    witness(bad)
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        check(case, path, bad)
        marks(case, path, bad)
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
