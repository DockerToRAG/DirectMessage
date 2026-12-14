# -*- coding: utf-8 -*-
"""쪽 라벨 — **단조성 · I3-P · 마지막 절 제외**.

## 왜 원문을 다시 읽는가

기댓값을 제품 코드에서 유도하면 상수를 바꿔도 기대가 같이 바뀌어 변이를
잡지 못한다 (AGENTS.md §6.5). 그래서 이 검사는 `w:sectPr` 과
`w:lastRenderedPageBreak` 를 **원문 XML 에서 독립으로** 센다.

## 보는 것 넷

    ① 마지막 절 제외   본문 끝 `sectPr` **뒤**에 만든 경계 수 == 0
    ② 경계를 만든 절    **다음 절**의 종류로 열거값별로 원문과 대조 (F-104)
    ③ 쪽 단조성        문서 순서로 π₀·π₁ 이 감소하지 않는다
    ④ I3-P            B₀ ⊆ B₁ — **추론은 더하기만 한다** (D-36)
    ⑤ 판정            provenance 가 세 갈래뿐이고 **원문의** 캐시 유무와 맞는가

여기에 **합성 증인** 일곱 묶음이 붙는다 — `witness()` 가 표지의 네 갈래를
(D-54 · D-108), `witness_rows()` 가 **한 행 안의 같은 넘김을 하나로 묶는가**
를 (F-68), `witness_cache()` 가 **캐시가 경계 어디에 있든 캐시 문서인가**를
(F-92), `witness_tall()` 이 **쪽 높이를 넘는 블록이 걸친 쪽을 세는가**를
(F-93), `witness_kind()` 가 **절 나눔 종류를 다음 절에서 읽는가**를 (F-104),
`witness_blank()` 가 **빈 문단을 사이에 둔 선언 경계와 캐시를 하나로 접는가**를
(F-105), `witness_renumber()` 가 **P₁ 의 다시 매기기가 절 종류를 원천에서
읽는가**를 (F-107) 고정한다. 일곱 다 기댓값을 글자로 적는다.

### ① 이 왜 필요한가

본문 끝 `sectPr`(`Section.at == -1`)은 **뒤에 내용이 없으므로** 그 뒤에 쪽
경계가 없다. 그 끝 자리 `-1` 을 다른 절처럼 `at + 1` 로 옮기면 경계가
`body[0]` 에 생겨 **첫 블록부터 쪽 번호가 밀린다**.

본문 끝 `sectPr` 의 **종류**는 쓰인다 — 마지막 절의 시작, 곧 마지막 부착 절
뒤의 경계를 정한다 (② · F-104). 그 경계의 원천은 `sectPr@<부착 절>→-1
<종류>` 꼴이라 `sectPr@-1` 로 시작하지 않는다. ① 이 세는 것은 본문 끝 절이
**자기 끝 뒤에** 만든 경계뿐이다.

### ② 의 기댓값 — 다음 절의 종류

`w:sectPr` 은 자기 절의 **끝** 문단에 붙고, 그 안의 `w:type` 은 **이 절이
앞 절에 대해 어떻게 놓이는가**다 (ECMA-376 Part 1 `w:type`). 그래서 절 k 끝
뒤의 경계는 **절 k+1** 의 종류가 정한다. 전에는 이 검사도 제품과 같이 절 k
**자신의** 종류를 셌다 — 같은 오독을 나눠 가져 초록이었다 (F-104).

### ③ 이 허용하는 것

블록 안에 경계가 여럿이면 **여는 번호**가 건너뛴다 (`[Page_3-5]` → `[Page_6]`).
감소만 막는다. 걸친 블록은 표지를 **범위로** 내므로 그 블록 안에서 지나간
쪽은 출력에 남는다 — 그것이 `marks()` ④ 다.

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

from word2md import ir0                              # noqa: E402
from word2md import parse                            # noqa: E402
from word2md.__main__ import convert                 # noqa: E402
from word2md import emit                             # noqa: E402
from word2md import lower                            # noqa: E402
from word2md import materialize                      # noqa: E402
from word2md.dla import pages as _pages              # noqa: E402
from word2md.dla import pipeline, refined            # noqa: E402

W = parse.W

# 쪽을 나누지 않는 절 종류. `continuous` 는 같은 쪽에서 이어진다
NO_BREAK = ("continuous",)

# 출력의 쪽 표지. **두 꼴을 함께 받는다** — 한 쪽에 담긴 블록의 `[Page_n]` 과
# 걸친 블록의 `[Page_a-b]` 다. 여는 쪽은 둘 다 첫 수(`group(1)`)다
PAGE = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$", re.M)


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def source(path):
    """원문에서 **독립으로** 센다. `parse.py` 를 쓰지 않는다."""
    out = {"경계": {}, "끝": {}, "캐시": 0, "br": 0, "before": 0}
    with zipfile.ZipFile(path) as zf:
        root = ET.fromstring(zf.read("word/document.xml"))
    body = root.find(W + "body")
    if body is None:
        return out

    def kind_of(node):
        found = node.find(W + "type")
        return (found.get(W + "val", "nextPage") if found is not None
                else "nextPage")

    # 절을 **본문 순서로** 늘어놓는다 — (끝나는 블록 번호, 종류). 블록은 본문
    # 직속 `w:p`·`w:tbl`·`w:sdt` 이고, 본문 끝 `sectPr` 은 블록이 없다(-1)
    blocks = [child for child in body
              if child.tag in (W + "p", W + "tbl", W + "sdt")]
    order = []
    for index, child in enumerate(blocks):
        for para in child.iter(W + "p"):
            props = para.find(W + "pPr")
            if props is None:
                continue
            for node in props.findall(W + "sectPr"):
                order.append((index, kind_of(node)))
    for child in body:
        if child.tag == W + "sectPr":
            key = kind_of(child)
            out["끝"][key] = out["끝"].get(key, 0) + 1
            order.append((-1, key))
    # 절 k 끝 뒤의 경계 = **절 k+1 의 종류** (F-104). 뒤에 블록이 없는 절
    # (본문 끝 · 마지막 블록에 붙은 절)은 경계를 만들지 않는다
    for (at, _), (_, key) in zip(order, order[1:]):
        if 0 <= at < len(blocks) - 1:
            out["경계"][key] = out["경계"].get(key, 0) + 1
    for para in body.iter(W + "p"):
        props = para.find(W + "pPr")
        if props is not None and props.find(W + "pageBreakBefore") is not None:
            out["before"] += 1
    out["캐시"] = len(list(root.iter(W + "lastRenderedPageBreak")))
    out["br"] = sum(1 for node in root.iter(W + "br")
                    if node.get(W + "type") == "page")
    # 경계를 만드는 절 = 다음 절의 종류가 나누는 것
    out["절경계"] = sum(n for k, n in out["경계"].items() if k not in NO_BREAK)
    return out


def _sources(bound) -> tuple:
    """경계 하나의 원천들. **구조를 그대로 읽는다** (D-88).

    전에는 `evidence.startswith("sectPr")` 로 봤다. 묶음이 생기면
    `sorted()` 가 `sectPr` 를 뒤로 밀어 `page_marks[0] + sectPr@2
    nextPage` 가 되고 그 검사가 **절 경계를 통째로 놓쳤다** — 실측
    `tdf81345` 에서 경계는 올바르게 있는데 "원문 1 / P₀ 0" 으로 나왔고
    F-38 로 **제품 결함으로 잘못 등록했다.**

    그 뒤 `Boundary` 가 `sources` 를 목록으로 담게 됐다. 문자열을 쪼개는
    대신 **구조를 읽는다** — 쪼개는 쪽은 구분자가 바뀌면 다시 조용히
    틀린다.
    """
    return tuple(bound.sources)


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

    # ② 경계를 만든 절의 수 (열거값별). 기댓값은 원문의 **다음 절** 종류다
    # (F-104). 두 쪽의 열거값을 **합쳐** 본다 — 기댓값 쪽만 돌면 원문에 없는
    # 종류로 만든 경계가 보이지 않는다
    by_kind = {}
    for b in bounds:
        for piece in _sources(b):
            if not piece.startswith("sectPr"):
                continue
            key = piece.split()[-1]
            by_kind[key] = by_kind.get(key, 0) + 1
    for key in sorted(set(want["경계"]) | set(by_kind)):
        got = by_kind.get(key, 0)
        expect = 0 if key in NO_BREAK else want["경계"].get(key, 0)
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

    # ⑤ 판정은 세 갈래뿐이고 **원문의 캐시 유무**와 맞는다 (F-92).
    #
    # 캐시 유무는 원문에서 독립으로 센 `w:lastRenderedPageBreak` 로 본다 —
    # 머리 · 블록 안 · 선언 경계와 같은 자리를 가리지 않는다. 전에는
    # `told.cached`(판정에 쓴 머리 캐시 수)와 견줬다. 그 수는 캐시가 블록
    # 안이나 선언 경계와 같은 자리에만 있는 문서에서 0 이어서 그 문서의
    # `estimated` 를 맞다고 받았다
    told = getattr(labels, "verdict", None)
    if told is None:
        bad.append("%s — `verdict` 가 없다" % case)
    elif told.provenance not in ("cached", "cached_low", "estimated"):
        bad.append("%s — 모르는 provenance `%s`" % (case, told.provenance))
    elif bool(want["캐시"]) != (told.provenance != "estimated"):
        bad.append("%s — provenance `%s` 인데 원문 캐시가 %d개다"
                   % (case, told.provenance, want["캐시"]))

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
        ③ **표식의 꼴** — 네 갈래가 각각 무엇을 내는가 (아래 표)

    ② 가 D-35 의 "블록 안에서만 지나간 쪽은 건너뛴다" 다.

    ③ 은 **출력 쪽 끝단**이다 — ①② 는 `_carry_pages` 가 실은 속성까지만
    보므로, 내는 쪽이 그 속성을 무시해도 초록이다. `page_span` 을 읽는 제품
    코드가 한 곳도 없던 동안 ①② 가 초록이었다 (D-35 보강 · **사용자 결정
    2026-12-09**). 기댓값은 **글자로 적는다** (§6.5).

        page 만        `[Page_n]`
        page + span    `[Page_a-b]`      걸친 쪽을 범위로 낸다
        span 만        **내지 않는다**   쪽이 안 올랐으므로 그 쪽의 표식은
                                        앞 블록이 이미 냈다 — 여기서 내면
                                        같은 쪽이 두 번 나온다 (위 ②)
        둘 다 없음     내지 않는다
    """
    def run(rows):
        nodes = tuple(refined.Node(path=p, tag=t) for p, t, _, _ in rows)
        pages = tuple(_pages.PageLabel(path=p, page=n, span=s,
                                       source="cached")
                      for p, _, n, s in rows)
        done = materialize._carry_pages(nodes, pages)
        return {node.path: dict(node.attrs) for node in done}

    def made(rows):
        """`_carry_pages` → ℓ(`lower.page_mark`) → E. 한 블록이 내는 줄들."""
        nodes = tuple(refined.Node(path=p, tag=t) for p, t, _, _ in rows)
        pages = tuple(_pages.PageLabel(path=p, page=n, span=s,
                                       source="cached")
                      for p, _, n, s in rows)
        done = materialize._carry_pages(nodes, pages)
        shown = {}
        for node in done:
            mark = lower.page_mark(node)
            shown[node.path] = ([emit._BLOCK[type(mark)](mark)]
                                if mark is not None else [])
        return shown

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

    # ③ 네 갈래의 표식. **기댓값을 글자로 적는다**
    shown = made((("body[0]", "text", 1, (1, 2)),      # page + span
                  ("body[1]", "text", 2, (2, 2)),      # page 만
                  ("body[2]", "text", 2, (2, 4)),      # span 만
                  ("body[3]", "text", 4, (4, 4)),      # page 만
                  ("body[4]", "text", 4, (4, 4))))     # 둘 다 없음
    for where, want in (("body[0]", ["[Page_1-2]"]),
                        ("body[1]", ["[Page_2]"]),
                        ("body[2]", []),
                        ("body[3]", ["[Page_4]"]),
                        ("body[4]", [])):
        if shown.get(where) != want:
            bad.append("증인③ — %s 의 표식이 %r 다 (기대 %r)"
                       % (where, shown.get(where), want))

    shown = made((("body[0]", "table", 3, (3, 5)),
                  ("body[1]", "text", 5, (5, 5))))
    for where, want in (("body[0]", ["[Page_3-5]"]),
                        ("body[1]", ["[Page_5]"])):
        if shown.get(where) != want:
            bad.append("증인③ — 걸친 표 뒤 %s 의 표식이 %r 다 (기대 %r)"
                       % (where, shown.get(where), want))


def witness_rows(bad: list) -> None:
    """합성 증인 — **한 행 안의 같은 쪽 넘김을 하나로 묶는다** (F-68).

    Word 는 쪽 넘김이 지나간 **칸마다** `w:lastRenderedPageBreak` 를 적는다.
    넓은 표의 한 행에서 넘김 **하나**가 캐시 여러 개가 되므로, 캐시를 하나씩
    경계로 세면 쪽 수가 부풀고 `[Page_a-b]` 의 오른쪽 끝이 실제보다 커진다.

    묶는 단위는 **행**이고 **칸 안에서는 묶지 않는다** — 한 칸에 둘이면 그
    칸 자신이 두 쪽에 걸친 것이다(높은 칸).

    기댓값을 **글자로 적는다** (§6.5) — 제품 상수에서 끌어오지 않는다.

        ⓐ 한 행 3칸에 각각 하나        경계 1 · 표의 범위 `2-2`
        ⓑ 서로 다른 2행에 각각 하나     경계 2 · 표의 범위 `2-3`
        ⓒ 한 칸 안에 2개              경계 2 · 표의 범위 `2-3`
        ⓓ 행 3칸 + 그 중 한 칸에 2개   경계 2 · 표의 범위 `2-3`

    **ⓐ 만으로는 "모두 묶는" 변이가 초록으로 지나간다** — ⓑⓒⓓ 가 칸과 행을
    가르는 자리다. 두 변이(모두 묶는다 / 아무것도 묶지 않는다)에서 각각
    Red 임을 보고에 적는다.

    코퍼스 출력으로는 이 정책이 서지 않는다 — 상시 20문서에는 이 증인이
    없으면 Red 를 만드는 행이 없다. 그 수는 측정 기록이 가진다
    (`05_external/results/Q82_row.txt`).

    첫 칸의 캐시는 `seen_text` 가 거짓이라 **쪽을 여는** 경계가 되고 그래서
    표가 2쪽에서 시작한다 — 범위의 왼쪽 수 `2` 가 그것이다.
    """
    def made(spec):
        """행 명세 → (경계 수, 표의 범위 글자).

        명세는 **행 → 칸 → 문단마다 캐시 몇 개**다. 문단마다 글자를 하나
        두므로 두 번째 캐시부터는 앞에 글자가 있다.
        """
        table = ir0.Table(rows=tuple(
            ir0.Row(cells=tuple(
                ir0.Cell(blocks=tuple(
                    ir0.Paragraph(inlines=(ir0.Run(text="가"),),
                                  page_marks=(0,) * count)
                    for count in cell))
                for cell in row))
            for row in spec))
        labels, bounds = _pages.label(ir0.Document(body=(table,)))
        return len(bounds), "%d-%d" % labels[0].span

    for tag, spec, count, span in (
            ("ⓐ", ((((1,), (1,), (1,))),), 1, "2-2"),
            ("ⓑ", (((1,),), ((1,),)), 2, "2-3"),
            ("ⓒ", (((1, 1),),), 2, "2-3"),
            ("ⓓ", ((((1,), (1, 1), (1,))),), 2, "2-3")):
        got, range_ = made(spec)
        if got != count:
            # 어느 쪽으로 어긋났는지 **글로 가린다** — 많으면 칸마다 세는
            # 것이고, 적으면 한 칸 안의 둘까지 묶은 것이다
            why = ("**한 행의 같은 넘김을 칸마다 세고 있다**" if got > count
                   else "**한 칸 안의 둘까지 묶었다**")
            bad.append("증인%s — 경계가 %d개다 (기대 %d). %s"
                       % (tag, got, count, why))
        if range_ != span:
            bad.append("증인%s — 표의 범위가 `%s` 다 (기대 `%s`)"
                       % (tag, range_, span))


def witness_cache(bad: list) -> None:
    """합성 증인 — **캐시가 경계 어디에 있든 캐시 문서다** (F-92 · D-88).

    `P₁` 은 캐시 문서에 추정 경계를 더하지 않는다 — `B₁ = B₀` (D-36 ·
    `PAGE_CRITERION.md` §6). 캐시 문서인가는 경계 **어디든**(머리 · 블록 안)
    **원천(`sources`)에 캐시가 있는가**로 가른다. 전에는 블록 머리의
    `source == "cached"` 만 보아, 캐시가 블록 안에만 있거나 선언 경계와 같은
    자리여서 `source` 가 `schema` 로 합쳐진 문서를 "캐시 없음" 으로 읽고 추정
    경계를 겹쳐 더했다.

    세 문서의 기하는 같다 — 쪽 높이 1000 twip, 본문 문단 하나가 600 twip
    (`lineRule="exact"`)이라 추정기는 문단 둘을 한 쪽에 넣지 않는다. 추정
    경계는 `B₁ ∖ B₀` 의 `(block, inside)` 로 센다. 기댓값을 **글자로 적는다**
    (§6.5).

        ㉮ 캐시가 표 둘째 행에만 있다 (블록 안)        추정 경계 0 · `cached`
        ㉯ 캐시가 `w:br type="page"` 와 같은 자리다     추정 경계 0 · `cached`
        ㉰ 대조 — 캐시가 없다                          추정 경계 3 · `estimated`

    ㉰ 가 없으면 "어느 문서에도 더하지 않는다" 변이가 초록으로 지나간다.
    ㉮㉯ 의 `cached` 는 **판정할 자료가 없을 때의 선택**이다 — 판정의 `y_j` 는
    선언 없는 머리 캐시뿐이라 둘 다 0 개이고, 그때 `CE`·`τ` 를 내지 않는다
    (`pages.refine` · `pages._cached_heads` 머리말). ㉯ 는 선언과 같은 자리의
    캐시를 `y_j` 에 넣지 않는다는 쪽도 지킨다 — 넣으면 `cached_low` 가 된다.
    """
    tall = {"pPr/spacing": ir0.Prop(attrs=(("line", "600"),
                                           ("lineRule", "exact")))}
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def para(*inlines, marks=()):
        return ir0.Paragraph(inlines=inlines or (ir0.Run(text="가"),),
                             props=tall, page_marks=marks)

    def made(body):
        """본문 → (`B₁ ∖ B₀` 의 수, provenance)."""
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return len(key1 - key0), labels.verdict.provenance

    table = ir0.Table(rows=(
        ir0.Row(cells=(ir0.Cell(blocks=(para(),)),)),
        ir0.Row(cells=(ir0.Cell(blocks=(para(marks=(0,)),)),))))
    for tag, body, count, kind in (
            ("㉮", (table, para(), para(), para()), 0, "cached"),
            ("㉯", (para(ir0.Run(text="가"), ir0.Break(kind="page")),
                   para(marks=(0,)), para(), para(), para()), 0, "cached"),
            ("㉰", (para(), para(), para(), para()), 3, "estimated")):
        got, told = made(body)
        if got != count:
            why = ("**캐시 문서를 '캐시 없음' 으로 읽었다**" if count == 0
                   else "캐시가 없는 문서의 추정이 달라졌다")
            bad.append("증인%s — 추정 경계가 %d개다 (기대 %d). %s"
                       % (tag, got, count, why))
        if told != kind:
            bad.append("증인%s — provenance `%s` 다 (기대 `%s`)"
                       % (tag, told, kind))


def witness_tall(bad: list) -> None:
    """합성 증인 — **쪽 높이를 넘는 블록이 걸친 쪽을 센다** (F-93 · D-108).

    캐시가 없는 문서에서 추정기는 블록이 쪽 높이를 넘으면 그 블록 안에서 쪽이
    넘어간다고 센다. 그 넘김을 **블록 안 경계**(`inside ≥ 1`)로 더해야 뒤의
    쪽 번호가 그것을 세고 그 블록의 `span` 이 범위가 된다. 전에는 쪽 번호를
    다시 매기는 자리가 경계만 세어 그 넘김을 버렸다 — 걸친 블록이 한 쪽으로
    나오고 그 뒤의 쪽 번호가 모두 작았다.

    쪽 높이는 1000 twip 이다. 큰 표는 행 다섯이 `trHeight` 500 이라 2500 twip
    (쪽 높이의 2.5배)이고, 문단 높이는 `lineRule="exact"` 로 정한다. 기댓값을
    **글자로 적는다** (§6.5).

        ㉠ 큰 표 · 문단 400              [Page_1-3] · [Page_3]
           문단이 표 끝 쪽의 남은 500 에 들어간다
        ㉡ 큰 표 · 문단 600              [Page_1-3] · [Page_4]
           남은 500 을 넘어 다음 쪽에서 시작한다
        ㉢ 문단 400 · 큰 표 · 문단 400   [Page_1] · [Page_2-4] · [Page_4]
           표가 남은 600 에 들어가지 않아 2쪽에서 시작한다
        ㉣ ㉠ 의 표 셋째·다섯째 행 머리에 캐시 — 캐시 문서이고 ㉠ 과 같다

    **블록 안 경계의 뜻은 캐시의 것과 같다** — 그 블록 안 k 번째 쪽 넘김이고
    `page` 는 그것이 여는 쪽이다. ㉠ 의 추정 경계와 ㉣ 의 캐시 경계가 같은
    `(block, inside, page)` 열을 내는지 본다.

        ㉤ 큰 표 안에 선언된 쪽 나눔(`w:br`)이 있다     더한 경계 0
           블록 안 자리를 모르므로 추정 넘김을 선언 경계와 한 줄로 셀 수
           없다 — 그 블록의 넘김은 선언이 맡는다 (`pages.refine`)
    """
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def para(height, *inlines, marks=()):
        spacing = ir0.Prop(attrs=(("line", str(height)),
                                  ("lineRule", "exact")))
        return ir0.Paragraph(inlines=inlines or (ir0.Run(text="가"),),
                             props={"pPr/spacing": spacing},
                             page_marks=marks)

    def table(*cells):
        """행마다 칸 하나 · `trHeight` 500."""
        high = {"trPr/trHeight": ir0.Prop(attrs=(("val", "500"),))}
        return ir0.Table(rows=tuple(
            ir0.Row(cells=(ir0.Cell(blocks=(cell,)),), props=high)
            for cell in cells))

    def made(body):
        """본문 → (표지 열, 블록 안 경계 열, 더한 경계 수)."""
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        nodes = tuple(refined.Node(path="body[%d]" % i, tag="text")
                      for i in range(len(body)))
        shown = []
        for node in materialize._carry_pages(nodes, labels.pages1):
            mark = lower.page_mark(node)
            if mark is not None:
                shown.append(emit._BLOCK[type(mark)](mark))
        inner = [(b.block, b.inside, b.page) for b in labels.bounds1
                 if b.inside]
        return shown, inner, len(labels.bounds1) - len(labels.bounds0)

    plain = table(*(para(400) for _ in range(5)))
    cached = table(para(400), para(400), para(400, marks=(0,)), para(400),
                   para(400, marks=(0,)))
    declared = table(para(400), para(400),
                     para(400, ir0.Run(text="가"), ir0.Break(kind="page"),
                          ir0.Run(text="가")),
                     para(400), para(400))
    first = [("body[0]", 1, 2), ("body[0]", 2, 3)]
    for tag, body, want, inner in (
            ("㉠", (plain, para(400)), ["[Page_1-3]", "[Page_3]"], first),
            ("㉡", (plain, para(600)), ["[Page_1-3]", "[Page_4]"], first),
            ("㉢", (para(400), plain, para(400)),
             ["[Page_1]", "[Page_2-4]", "[Page_4]"],
             [("body[1]", 1, 3), ("body[1]", 2, 4)]),
            ("㉣", (cached, para(400)), ["[Page_1-3]", "[Page_3]"], first)):
        shown, got, _ = made(body)
        if shown != want:
            bad.append("증인%s — 표지가 %r 다 (기대 %r). **걸친 블록의 "
                       "넘김을 쪽 번호에서 버렸다**" % (tag, shown, want))
        if got != inner:
            bad.append("증인%s — 블록 안 경계가 %r 다 (기대 %r)"
                       % (tag, got, inner))
    _, _, added = made((declared, para(400)))
    if added:
        bad.append("증인㉤ — 선언된 쪽 나눔이 있는 블록에 경계 %d개를 "
                   "더했다 (기대 0)" % added)


def witness_kind(bad: list) -> None:
    """합성 증인 — **절 나눔 종류는 다음 절의 `w:type` 에서 읽는다** (F-104).

    `w:sectPr` 은 자기 절의 **끝** 문단에 붙고, 그 안의 `w:type` 은 **이 절이
    앞 절에 대해 어떻게 놓이는가**다 (ECMA-376 Part 1 `w:type`). 그래서 절 k
    끝 뒤의 경계는 **절 k+1** 의 종류가 정하고, 마지막 부착 절 뒤는 본문 끝
    `sectPr` 의 종류가 정한다. 두 읽기는 이웃 절의 종류가 같으면 같은 답을
    내고, `continuous` 와 나누는 종류가 섞이면 한 절씩 어긋난다.

    ② 의 독립 기댓값이 전에 제품과 같은 오독을 했으므로 여기서는 기댓값을
    **글자로 적는다** (§6.5). 본문은 글자 문단이고 부착 절은 `body[1]` ·
    `body[3]` 끝에 있다. 경계는 `(블록, 안, 여는 쪽, 종류)` 로 본다 — 종류는
    원천 글자의 마지막 낱말이다 (② 와 같은 읽기).

        Ⓐ 부착 nextPage · 부착 continuous · 끝 nextPage     문단 다섯
             body[1] 뒤 없음 · body[3] 뒤 하나     body[4] · 2쪽 · nextPage
        Ⓑ 부착 continuous · 부착 nextPage · 끝 continuous   문단 다섯
             body[1] 뒤 하나 · body[3] 뒤 없음     body[2] · 2쪽 · nextPage
        Ⓒ 부착 nextPage · 끝 oddPage                         문단 셋
             body[1] 뒤가 홀수 쪽으로 민다          body[2] · 3쪽 · oddPage
    """
    def made(size, kinds):
        """문단 `size` 개 · `kinds` = (끝 블록, 종류) 열 → 경계 열."""
        doc = ir0.Document(
            body=tuple(ir0.Paragraph(inlines=(ir0.Run(text="가"),))
                       for _ in range(size)),
            sections=tuple(ir0.Section(at=at, kind=kind)
                           for at, kind in kinds))
        _, bounds = _pages.label(doc)
        return [(b.block, b.inside, b.page,
                 [piece.split()[-1] for piece in _sources(b)
                  if piece.startswith("sectPr")])
                for b in bounds]

    for tag, size, kinds, want in (
            ("Ⓐ", 5, ((1, "nextPage"), (3, "continuous"), (-1, "nextPage")),
             [("body[4]", 0, 2, ["nextPage"])]),
            ("Ⓑ", 5, ((1, "continuous"), (3, "nextPage"), (-1, "continuous")),
             [("body[2]", 0, 2, ["nextPage"])]),
            ("Ⓒ", 3, ((1, "nextPage"), (-1, "oddPage")),
             [("body[2]", 0, 3, ["oddPage"])])):
        got = made(size, kinds)
        if got != want:
            bad.append("증인%s — 절 경계가 %r 다 (기대 %r). **절 k 끝 뒤의 "
                       "경계는 절 k+1 의 종류가 정한다**" % (tag, got, want))


def witness_blank(bad: list) -> None:
    """합성 증인 — **빈 문단을 사이에 둔 선언 경계와 캐시를 하나로 접는다** (F-105).

    문단 끝의 `w:br type="page"` 는 다음 블록을 연다. 그 블록이 **런이 없는**
    빈 문단이면 Word 는 그 쪽 시작을 거기 적지 못하고 **다음 런이 있는 블록
    머리**에 캐시를 적는다. 그 캐시는 같은 쪽 시작의 기록이다 — 따로 세면 한
    쪽 시작이 두 쪽이 된다. 선언 경계에 접고(선언이 이긴다) 원천에 캐시를
    남긴다. 사이에 런 있는 문단이나 표가 있으면 접지 않는다. 캐시 문단의
    머리에 선언이 함께 있어도 접지 않는다 — 그 캐시는 그 선언의 기록이다.

    기댓값을 **글자로 적는다** (§6.5). 경계는 `(블록, 안, 여는 쪽, 원천에
    캐시가 있는가)` 로 본다.

        Ⅰ 글자 + 끝 수동 나눔 · 빈 문단 · 머리 캐시 + 글자
             경계 하나 — 빈 문단이 연다            body[1] · 2쪽 · 캐시 있음
        Ⅱ 대조 — 가운데 문단에 글자가 있다
             경계 둘                              body[1] · 2쪽 · body[2] · 3쪽
        Ⅲ 대조 — 빈 문단과 캐시 문단 사이에 표가 있다
             경계 둘                              body[1] · 2쪽 · body[3] · 3쪽
        Ⅳ 대조 — 캐시 문단 머리에 `pageBreakBefore` 가 함께 있다
             경계 둘                              body[1] · 2쪽 · body[2] · 3쪽
    """
    def text(*inlines, marks=()):
        return ir0.Paragraph(inlines=inlines or (ir0.Run(text="가"),),
                             page_marks=marks)

    def made(body):
        """본문 → `(블록, 안, 여는 쪽, 원천에 캐시)` 열."""
        _, bounds = _pages.label(ir0.Document(body=body))
        return [(b.block, b.inside, b.page,
                 any(piece.startswith("page_marks[") for piece in _sources(b)))
                for b in bounds]

    broken = text(ir0.Run(text="가"), ir0.Break(kind="page"))
    cached = text(marks=(0,))
    table = ir0.Table(rows=(ir0.Row(cells=(ir0.Cell(blocks=(text(),)),)),))
    # `w:pageBreakBefore` 를 값 없이 선언한 문단 — 값이 없으면 켬이다
    before = ir0.Paragraph(inlines=(ir0.Run(text="가"),), page_marks=(0,),
                           props={"pPr/pageBreakBefore": ir0.Prop()})
    for tag, body, want in (
            ("Ⅰ", (broken, ir0.Paragraph(), cached),
             [("body[1]", 0, 2, True)]),
            ("Ⅱ", (broken, text(), cached),
             [("body[1]", 0, 2, False), ("body[2]", 0, 3, True)]),
            ("Ⅲ", (broken, ir0.Paragraph(), table, cached),
             [("body[1]", 0, 2, False), ("body[3]", 0, 3, True)]),
            ("Ⅳ", (broken, ir0.Paragraph(), before),
             [("body[1]", 0, 2, False), ("body[2]", 0, 3, True)])):
        got = made(body)
        if got != want:
            bad.append("증인%s — 경계가 %r 다 (기대 %r). **런 없는 문단 뒤의 "
                       "캐시는 그 문단을 연 선언 경계의 기록이다**"
                       % (tag, got, want))


def witness_renumber(bad: list) -> None:
    """합성 증인 — **P₁ 의 다시 매기기가 절 종류를 원천에서 읽는다** (F-107).

    `refine` 은 더한 경계가 끼어들 수 있으므로 쪽 번호를 경계 열에서 다시
    매긴다. 그때 절 종류(`oddPage`·`evenPage`)를 **원천 목록**(`sources`)의
    조각에서 읽어야 한다. 원천을 이은 표시용 글자(`evidence`)의 머리로 읽으면,
    절 원천이 다른 원천(캐시 · `pageBreakBefore`)과 합쳐진 경계에서 `sectPr@…`
    가 머리에 오지 않아 종류를 잃고 한 쪽만 민다 (D-88 · F-38 과 같은 꼴).
    `P₀` 는 낱 신호를 보므로 맞고, 출력이 쓰는 `P₁` 쪽 번호만 틀린다.

    본문은 글자 문단 셋이고 부착 절이 `body[1]` 끝에(`nextPage`) 있고 본문 끝
    절이 `oddPage` 다 — 1쪽에서 끝난 절 뒤의 경계가 다음 홀수 쪽 3 을 연다
    (빈 쪽 2 를 건너뛴다). 쪽 기하가 없어 추정 경계는 더해지지 않는다.
    기댓값을 **글자로 적는다** (§6.5).

        ㈎ body[2] 머리에 캐시가 겹친다             P₁ 쪽 1 · 1 · 3
        ㈏ body[2] 에 `pageBreakBefore` 가 겹친다     P₁ 쪽 1 · 1 · 3
    """
    def made(last):
        """셋째 문단 → 블록마다의 `P₁` 쪽."""
        doc = ir0.Document(
            body=(ir0.Paragraph(inlines=(ir0.Run(text="가"),)),
                  ir0.Paragraph(inlines=(ir0.Run(text="가"),)), last),
            sections=(ir0.Section(at=1, kind="nextPage"),
                      ir0.Section(at=-1, kind="oddPage")))
        return [label.page for label in pipeline.run(doc).pages1]

    cached = ir0.Paragraph(inlines=(ir0.Run(text="가"),), page_marks=(0,))
    # `w:pageBreakBefore` 를 값 없이 선언한 문단 — 값이 없으면 켬이다
    before = ir0.Paragraph(inlines=(ir0.Run(text="가"),),
                           props={"pPr/pageBreakBefore": ir0.Prop()})
    for tag, last in (("㈎", cached), ("㈏", before)):
        got = made(last)
        if got != [1, 1, 3]:
            bad.append("증인%s — P₁ 쪽이 %r 다 (기대 [1, 1, 3]). **다시 매기기는 "
                       "절 종류를 원천 조각에서 읽는다**" % (tag, got))


def marks(case: str, path: str, bad: list) -> None:
    """**쪽 표지 완전성** (F-28 · D-54).

        ① 출력의 표지는 **오름차순**이다
        ② 쪽마다 **한 번만** 나온다
        ③ **어떤 블록이 시작하는 쪽은 모두** 표지를 가진다
        ④ **범위 표지**(`[Page_a-b]`)와 걸친 블록이 **양쪽으로** 맞는다

    블록 **안에서만** 지나간 쪽은 빠져도 된다 — 그 쪽에서 시작하는 블록이
    없기 때문이다 (D-35 의 번호 건너뜀).

    ①②③ 은 표지의 **여는 쪽**(`a`)으로 센다. 표지가 두 꼴이므로 `PAGE` 가
    둘을 함께 받는다 — 한 꼴만 받으면 범위 표지가 **없는 것으로 보여** ③ 이
    거짓 손실을 낸다.

    ③④ 의 기댓값은 `pages1` 에서 **이 검사가 직접 센다**. 제품의 `_carry_pages`
    분기를 읽어 오면 결함을 그대로 베낀다 (§6.5).

    ④ 는 두 갈래를 **모두** 센다 — 범위로 내야 하는데 안 낸 블록과, 범위로
    내지 말아야 하는데 낸 블록이다 (§6.6).
    """
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    if not labels.pages1:
        return
    text, _ = convert(path)
    seen = list(PAGE.finditer(text))
    got = [int(m.group(1)) for m in seen]

    for index in range(1, len(got)):
        if got[index] <= got[index - 1]:
            bad.append("%s — 표지가 오름차순이 아니다 … %d → %d"
                       % (case, got[index - 1], got[index]))
    repeat = [n for n, count in collections.Counter(got).items() if count > 1]
    if repeat:
        bad.append("%s — 표지가 두 번 이상 나온 쪽 %s" % (case, sorted(repeat)))

    want, ranges, previous = [], [], 0
    for label in labels.pages1:
        if label.page > previous:
            want.append(label.page)
            if label.span[1] > label.span[0]:
                ranges.append("[Page_%d-%d]" % label.span)
        previous = max(previous, label.page)
    shown = [m.group(0) for m in seen if m.group(2)]
    lost = [x for x in ranges if x not in shown]
    if lost:
        bad.append("%s — **걸친 블록인데 범위 표지가 없다 %s** (출력 %s)"
                   % (case, lost[:6], shown[:6]))
    over = [x for x in shown if x not in ranges]
    if over:
        bad.append("%s — 걸치지 않았는데 범위 표지가 있다 %s"
                   % (case, over[:6]))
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
    witness_rows(bad)
    witness_cache(bad)
    witness_tall(bad)
    witness_kind(bad)
    witness_blank(bad)
    witness_renumber(bad)
    # 탐침·증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다
    synthetic = len(bad)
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
    print("어긋남 %d건 — 탐침·증인 %d건 · 문서 쪽 %d건 (문서 %d개)"
          % (len(bad), synthetic, len(bad) - synthetic, len(found)))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
