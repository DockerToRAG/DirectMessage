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

여기에 **합성 증인** 스물두 묶음이 붙는다 — `witness()` 가 표지의 네 갈래를
(D-54 · D-108), `witness_rows()` 가 **한 행 안의 같은 넘김을 하나로 묶는가**
를 (F-68), `witness_cache()` 가 **캐시가 경계 어디에 있든 캐시 문서인가**를
(F-92), `witness_tail()` 이 **마지막 캐시 뒤(꼬리)만 추정하는가**를 (D-156),
`witness_tall()` 이 **쪽 높이를 넘는 블록이 걸친 쪽을 세는가**를
(F-93), `witness_kind()` 가 **절 나눔 종류를 다음 절에서 읽는가**를 (F-104),
`witness_blank()` 가 **빈 문단을 사이에 둔 선언 경계와 캐시를 하나로 접는가**를
(F-105), `witness_renumber()` 가 **P₁ 의 다시 매기기가 절 종류를 원천에서
읽는가**를 (F-107), `witness_decl()` 이 **높이 추정기가 문단 서식 선언의
층(직접 · 번호 · 스타일 · 표 스타일 · 문서 기본값)과 표 행 · 칸 여백 ·
기본 문단 스타일의 글자 크기를 읽는가**를 (D-157 · F-97 · F-151 — 크기는 합성
`.docx`), `witness_glyph()` 가 **하이퍼링크 · 인라인 `Sdt`
안 글자도 줄 폭에 드는가**를 (F-96), `witness_floor()` 가 **들여쓰기가
칸이나 단의 폭을 다 먹어도 한 줄에 글자가 하나 이상 놓이는가**를 (F-159),
`witness_columns()` 가 **다단 절이 한 쪽에 단 수만큼 드는가**를 (F-108),
`witness_atleast()` 가 **`atLeast` 줄 간격이
최소값인가**를 (F-109), `witness_before()` 가 **칸 폭을 `gridBefore` 뒤의 격자
열에서 읽는가**를 (F-50), `witness_merge()` 가 **세로 병합 칸이 덮는 행들의
자리를 함께 쓰는가**를 (F-161), `witness_lists()` 가 **맨 위 목록의 가운데 글자 항목이
쪽을 열면 그 항목에서 목록을 끊는가**를 (D-160 · 합성 `.docx` 를 제품 전체로),
`witness_bundle()` 이 **캡션과 표가 둘 다 쪽을 열면 묶음 앞에 표지 하나인가**를
(F-112 · 합성 `.docx`), `witness_sdt()` 가 **블록 `Sdt` 가 연 쪽 · 걸친 쪽의
표지를 그 안쪽 첫 노드가 내는가**를 (F-113 · 합성 `.docx`), `witness_lead()` 가
**문단 머리의 쪽 나눔과 그 뒤 캐시를 한 넘김으로 접는가**를 (F-132),
`witness_turn()` 이 **앞 행의 넘김을 다음 행 칸의 첫 글자 앞에 이어 적은 캐시를
같은 넘김으로 세는가**를 (F-144), `witness_first()` 가 **문서 첫 블록의
`pageBreakBefore` 를 쪽 경계로 세지 않는가**를 (F-158 · 합성 `.docx`),
`witness_cell()` 이 **표 칸 안의 `w:br page` 를 쪽 경계로 세지 않는가**를
(F-160 · 합성 `.docx` — 기댓값은 Word 가 찍은 쪽 수) 고정한다. 스물둘 다
기댓값을 글자로 적는다.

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

import atexit
import collections
import dataclasses
import glob
import re
import os
import shutil
import sys
import tempfile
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
from word2md.dla import pipeline, refined, walk      # noqa: E402

W = parse.W

# 쪽을 나누지 않는 절 종류. `continuous` 는 같은 쪽에서 이어진다
NO_BREAK = ("continuous",)

# 출력의 쪽 표지. **두 꼴을 함께 받는다** — 한 쪽에 담긴 블록의 `[Page_n]` 과
# 걸친 블록의 `[Page_a-b]` 다. 여는 쪽은 둘 다 첫 수(`group(1)`)다
PAGE = re.compile(r"^\[Page_(\d+)(?:-(\d+))?\]$", re.M)

# **알려진 실패** (D-61 과 같은 꼴). `(문서, 쪽, F 번호)` — 쪽을 여는 블록이
# 있는데 출력에 표지가 없는 쪽이다 (`marks()` ③). 목록에 있는 쪽은 표시만
# 하고 **목록 밖의 쪽만** 빨간불이다. 고친 뒤 지우는 것을 잊으면 발화하지
# 않은 줄이 빨간불로 드러난다.
#
# F-66 의 남는 몫이다 — 하위 목록 묶음 안의 항목이 쪽을 열면 목록을 끊지
# 않기로 했고 그 쪽은 표지가 없다 (D-160).
KNOWN = (
    ("자동번호_시험문서", 2, "F-66"),
    ("자동번호_시험문서", 4, "F-66"),
    ("자동번호_시험문서", 9, "F-66"),
)


def known_as(case: str, page: int) -> str:
    """그 문서의 표지 없는 쪽이 **알려진 실패**인가. 맞으면 F 번호."""
    for want_case, want_page, code in KNOWN:
        if case == want_case and page == want_page:
            return code
    return ""


def stale_known(fired) -> list:
    """발화하지 않은 `KNOWN` 항목 — **낡은 항목** (D-61).

    고친 뒤 지우는 것을 잊으면 그 줄이 조용히 남아, 뒤에 같은 쪽이 **다른
    원인**으로 표지를 잃을 때 알려진 실패로 숨긴다.
    """
    return [one for one in KNOWN if one[:2] not in fired]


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

    코퍼스 출력으로는 이 정책이 서지 않는다 — 상시 묶음(`00_test`)에는 이
    증인이 없으면 Red 를 만드는 행이 없다. 그 수는 측정 기록이 가진다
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

    `P₁` 은 캐시 문서의 마지막 캐시 **앞**에 추정 경계를 더하지 않는다 —
    추정은 그 뒤(꼬리)에서만 한다 (D-36 · D-156). 캐시 문서인가, 그리고
    마지막 캐시가 어디인가는 경계 **어디든**(머리 · 블록 안) **원천
    (`sources`)에 캐시가 있는가**로 가른다. 전에는 블록 머리의
    `source == "cached"` 만 보아, 캐시가 블록 안에만 있거나 선언 경계와 같은
    자리여서 `source` 가 `schema` 로 합쳐진 문서를 "캐시 없음" 으로 읽고 추정
    경계를 겹쳐 더했다.

    세 문서의 기하는 같다 — 쪽 높이 1000 twip, 본문 문단 하나가 600 twip
    (`lineRule="exact"`)이라 추정기는 문단 둘을 한 쪽에 넣지 않는다. ㉮㉯ 는
    캐시 **앞**에 쪽 높이를 넘치는 문단 셋을 둔다 — 캐시를 못 보고 문서
    처음부터 추정하면 그 앞에 경계가 생긴다. 추정 경계는 `B₁ ∖ B₀` 의
    `(block, inside)` 열로 본다. 기댓값을 **글자로 적는다** (§6.5).

        ㉮ 캐시가 표 body[3] 둘째 행에만 있다 (블록 안)
             꼬리는 다음 블록 body[4] 부터 누적 0       body[5] · `cached`
        ㉯ 캐시가 body[3] 머리에서 `w:br type="page"` 와 같은 자리다
             꼬리는 body[3] 부터 누적 0                body[4] · body[5] · `cached`
        ㉰ 대조 — 캐시가 없다 (문서 전체가 꼬리)
                                    body[1] · body[2] · body[3] · `estimated`

    ㉰ 는 대조다 — 캐시가 없는 문서는 문서 전체가 꼬리다.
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
        """본문 → (`B₁ ∖ B₀` 의 `(block, inside)` 열, provenance)."""
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return sorted(key1 - key0), labels.verdict.provenance

    table = ir0.Table(rows=(
        ir0.Row(cells=(ir0.Cell(blocks=(para(),)),)),
        ir0.Row(cells=(ir0.Cell(blocks=(para(marks=(0,)),)),))))
    for tag, body, want, kind in (
            ("㉮", (para(), para(), para(), table, para(), para()),
             [("body[5]", 0)], "cached"),
            ("㉯", (para(), para(),
                   para(ir0.Run(text="가"), ir0.Break(kind="page")),
                   para(marks=(0,)), para(), para()),
             [("body[4]", 0), ("body[5]", 0)], "cached"),
            ("㉰", (para(), para(), para(), para()),
             [("body[1]", 0), ("body[2]", 0), ("body[3]", 0)], "estimated")):
        got, told = made(body)
        if got != want:
            # 어느 쪽으로 어긋났는지 **글로 가린다** — 기대에 없는 경계가
            # 있으면 캐시 앞까지 추정한 것이고, 모자라면 꼬리를 거른 것이다
            if kind == "estimated":
                why = "캐시가 없는 문서의 추정이 달라졌다"
            elif set(got) - set(want):
                why = ("**기대에 없는 경계가 있다 — 캐시 문서를 '캐시 없음' "
                       "으로 읽으면 캐시 앞에 생긴다**")
            else:
                why = "꼬리(마지막 캐시 뒤)의 추정 경계가 모자란다"
            bad.append("증인%s — 추정 경계가 %r 다 (기대 %r). %s"
                       % (tag, got, want, why))
        if told != kind:
            bad.append("증인%s — provenance `%s` 다 (기대 `%s`)"
                       % (tag, told, kind))


def witness_tail(bad: list) -> None:
    """합성 증인 — **캐시가 끝난 뒤(꼬리)만 추정한다** (D-156 · F-106).

    Word 가 쪽을 다 매기기 전에 저장한 문서는 캐시가 앞부분에만 있다. `P₁` 은
    마지막 캐시 경계 뒤를 캐시 없는 문서와 **같은 길**로 추정한다 — 같은 누적 ·
    같은 넘침 규칙 · 선언 경계 머리에서 누적 0 · 쪽 높이를 넘는 블록의 블록 안
    경계(F-93) · 기하가 없으면 하지 않음. 시작 자리만 다르다.

        마지막 캐시가 블록 머리     그 블록부터 누적 0
        마지막 캐시가 블록 안       **다음 블록부터** 누적 0 — 그 블록에서 캐시
                                   뒤에 남은 높이는 모른다

    마지막 캐시 **앞**은 메우지 않는다 — 캐시 사이를 추정으로 채우는 보충안은
    채택하지 않았다. 판정은 그대로다 — 꼬리에 추정 경계가 있어도 캐시 문서는
    `cached`/`cached_low` 이고, `added` 는 꼬리에서 더한 수다.

    기하는 `witness_cache` 와 같다 — 쪽 높이 1000 twip, 문단 높이는
    `lineRule="exact"` 로 정하고(괄호 안 수), 큰 표는 행 다섯이 `trHeight`
    500 이라 2500 twip 이다. 추정 경계는 `B₁ ∖ B₀` 의 `(block, inside)` 열로
    본다. 기댓값을 **글자로 적는다** (§6.5).

        ⑴ 꼬리가 쪽 높이의 여러 배 — 문단(600) 둘 · 머리 캐시 문단(600) ·
           문단(600) · 큰 표 · 문단(600)
             캐시 앞 body[0..1] 은 넘쳐도 그대로 · 꼬리는 body[2] 부터
             body[3] · body[4] · body[4] 안 1 · 안 2 · body[5]
        ⑵ 캐시 사이의 긴 구간 — 문단(600) · 머리 캐시 · 문단 셋 · 머리 캐시 ·
           문단 (모두 600)
             캐시 사이 body[1..4] 는 넘쳐도 그대로 · 꼬리는 body[5] 부터
             body[6]
        ⑶ 꼬리가 한 쪽 안 — 문단(600) 셋 · 머리 캐시 문단(400) · 문단(400)
             없음 — 캐시가 끝까지 있는 문서는 그대로
        ⑷ 마지막 캐시가 문단 body[1] 안 — 문단(600) · 캐시가 둘째 글자 앞에
           있는 문단(600) · 문단(450) 셋
             꼬리는 body[2] 부터 누적 0                 body[4]
             (body[1] 부터 세거나 그 높이를 들고 시작하면 body[2] 도 생긴다)
        ⑸ 꼬리 안의 선언 경계 — 문단(600) · 머리 캐시 문단(300) · 끝에
           `w:br type="page"` 가 있는 문단(300) · 문단(300) 넷
             body[3] 머리에서 누적 0                    body[6]
             (누적을 이어 가면 body[4] 가 생긴다)
        ⑹ 쪽 기하가 없는 캐시 문서 — ⑴ 의 본문에 절이 없다
             없음

    ⑴~⑹ 의 provenance 는 모두 `cached` 나 `cached_low` 다 — 판정 규칙은 이
    증인의 대상이 아니므로 둘 중 어느 쪽인지는 적지 않는다.
    """
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def para(height, *inlines, marks=()):
        spacing = ir0.Prop(attrs=(("line", str(height)),
                                  ("lineRule", "exact")))
        return ir0.Paragraph(inlines=inlines or (ir0.Run(text="가"),),
                             props={"pPr/spacing": spacing},
                             page_marks=marks)

    def big():
        """행 다섯 · 행마다 칸 하나 · `trHeight` 500."""
        high = {"trPr/trHeight": ir0.Prop(attrs=(("val", "500"),))}
        return ir0.Table(rows=tuple(
            ir0.Row(cells=(ir0.Cell(blocks=(para(400),)),), props=high)
            for _ in range(5)))

    def made(body, sections):
        """본문 → (`B₁ ∖ B₀` 의 `(block, inside)` 열, provenance, added)."""
        labels = pipeline.run(ir0.Document(body=body, sections=sections))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return (sorted(key1 - key0), labels.verdict.provenance,
                labels.verdict.added)

    many = (para(600), para(600), para(600, marks=(0,)), para(600), big(),
            para(600))
    broken = para(300, ir0.Run(text="가"), ir0.Break(kind="page"))
    for tag, body, sections, want in (
            ("⑴", many, page,
             [("body[3]", 0), ("body[4]", 0), ("body[4]", 1), ("body[4]", 2),
              ("body[5]", 0)]),
            ("⑵", (para(600), para(600, marks=(0,)), para(600), para(600),
                   para(600), para(600, marks=(0,)), para(600)), page,
             [("body[6]", 0)]),
            ("⑶", (para(600), para(600), para(600), para(400, marks=(0,)),
                   para(400)), page, []),
            ("⑷", (para(600), para(600, ir0.Run(text="가나"), marks=(1,)),
                   para(450), para(450), para(450)), page,
             [("body[4]", 0)]),
            ("⑸", (para(600), para(300, marks=(0,)), broken, para(300),
                   para(300), para(300), para(300)), page,
             [("body[6]", 0)]),
            ("⑹", many, (), [])):
        got, told, added = made(body, sections)
        if got != want:
            bad.append("증인%s — 추정 경계가 %r 다 (기대 %r). **추정은 마지막 "
                       "캐시 뒤(꼬리)에서만 캐시 없는 문서와 같은 길로 한다**"
                       % (tag, got, want))
        if told not in ("cached", "cached_low"):
            bad.append("증인%s — provenance `%s` 다 (기대 `cached` 나 "
                       "`cached_low` — 캐시 문서다)" % (tag, told))
        if added != len(want):
            bad.append("증인%s — added 가 %d 다 (기대 %d — 꼬리에서 더한 수)"
                       % (tag, added, len(want)))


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

        ㉤ 큰 블록 `Sdt`(문단 500 다섯 — 2500 twip)의 셋째 문단 글자
           가운데에 선언된 쪽 나눔(`w:br`)이 있다      더한 경계 0
           블록 안 자리를 모르므로 추정 넘김을 선언 경계와 한 줄로 셀 수
           없다 — 그 블록의 넘김은 선언이 맡는다 (`pages.refine`)
        ㉤′ ㉠ 의 표 셋째 행 칸 글자 가운데에 `w:br page`    ㉠ 과 같다
           표 칸 안의 나눔은 P₀ 경계가 아니다 (F-160) — 그 표의 넘김은
           추정이 맡는다

    ㉤ 의 큰 블록이 표가 아닌 까닭은 표 안에 선언 경계를 만들 길이 없어서다 —
    칸 안 `w:br page` 는 경계가 아니고(㉤′) 칸 안 `pageBreakBefore` 는 처음부터
    세지 않는다.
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
    declared = ir0.Sdt(blocks=(para(500), para(500),
                               para(500, ir0.Run(text="가"),
                                    ir0.Break(kind="page"),
                                    ir0.Run(text="가")),
                               para(500), para(500)))
    in_cell = table(para(400), para(400),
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
    shown, got, _ = made((in_cell, para(400)))
    if (shown, got) != (["[Page_1-3]", "[Page_3]"], first):
        bad.append("증인㉤′ — 표지 %r · 블록 안 경계 %r 다 (기대 ㉠ 과 같은 "
                   "%r · %r). **표 칸 안의 `w:br page` 는 P₀ 경계가 아니다 — "
                   "그 표의 넘김은 추정이 맡는다** (F-160)"
                   % (shown, got, ["[Page_1-3]", "[Page_3]"], first))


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


def witness_decl(bad: list) -> None:
    """합성 증인 — **높이 추정기가 문단 서식 선언의 층을 읽는다** (D-157 · F-97).

    문단 높이의 재료(줄 간격 · 앞뒤 간격 · 들여쓰기)는 여러 층에서 오고 속성마다
    가까운 층이 이긴다 — 문단 직접 > (들여쓰기만) 번호 수준 > 문단 스타일 사슬
    > 표 스타일 사슬 > 문서 기본값. 표 안 문단의 스타일이 기본 문단 스타일이면
    표 스타일이 문단 스타일보다 앞이다. 표 행의 `trHeight` 는 `hRule="exact"`
    일 때만 그 값이고 그 밖은 최소값이다. 칸 여백은 칸 높이에 더한다.

    쪽 높이 1000 twip · 쪽 폭 12000(Ⓘ 만 2000). 문단 높이는 `lineRule="exact"`
    줄(괄호 안 수) 하나에 앞뒤 간격을 더한 것이다. 추정 경계는 `B₁ ∖ B₀` 의
    블록 열이다. 기댓값을 **글자로 적는다** (§6.5).

        Ⓐ 스타일만 before 100 · after 100 — 문단(300) 넷 → 500 씩   body[2]
        Ⓑ Ⓐ 에 문단 직접 before 0 · after 0 — 직접이 이긴다 → 300 씩  body[3]
        Ⓒ 문서 기본값만 after 200 — 문단(300) 넷 → 500 씩            body[2]
        Ⓓ Ⓒ 에 스타일 after 0 — 스타일이 기본값을 이긴다 → 300 씩    body[3]
        Ⓔ 직접 선언 없음 · 스타일 줄 600 exact — 문단 넷 → 600 씩
                                                    body[1] · body[2] · body[3]
        Ⓕ 표 한 행 `trHeight` 300(hRule 없음) · 칸 문단(600) · 문단(500)
             행은 600 — 최소값이다                                   body[1]
        Ⓕ′ Ⓕ 의 `hRule="exact"` — 행은 300                           없음
        Ⓖ 기본 표 스타일의 칸 여백 위 100 · 아래 100 · 스타일 없는 표 한 행 ·
           칸 문단(400) · 문단(500) — 행은 600                       body[1]
        Ⓗ 기본 표 스타일 after 200 · 칸 문단(400)의 스타일은 기본 문단 스타일
           (after 0) — 표 스타일이 앞이다 → 행 600 · 문단(500)        body[1]
        Ⓗ′ Ⓗ 의 칸 문단 스타일이 기본이 아니다 — 문단 스타일이 앞 → 400  없음
        Ⓘ 쪽 폭 2000 · "가" 열 자(10pt — 2000 twip)·줄 400 · 번호 수준 들여쓰기
           left 1000 → 두 줄 800 · 문단(400)                         body[1]

    글자 크기도 층이다 (F-151 · D-168) — 런 · 문단 스타일 사슬이 침묵하면 그
    문단에 걸린 **기본 문단 스타일**의 크기가 문서 기본값보다 앞이다. 기본
    문단 스타일은 pStyle 이 없는 문단에만 걸린다. 그 크기는 원문 선언이라
    reader 를 거쳐야 하므로 이 셋은 합성 `.docx` 를 제품의 `parse` 로 읽는다.
    문단은 "가" 한 자(줄 간격 선언 없음 — 한 줄이 글자 크기)이고 여섯이다.

        Ⓙ 문서 기본값 sz 20 · 기본 문단 스타일 sz 24 · pStyle 없는 문단 —
           240 씩 → 넷째까지 960 · 다섯째가 넘친다                    body[4]
        Ⓙ′ Ⓙ 의 기본 문단 스타일에 sz 가 없다 — 문서 기본값 20 · 200 씩
           → 다섯째까지 1000 · 여섯째가 넘친다                        body[5]
        Ⓙ″ Ⓙ 의 문단이 pStyle "Other"(사슬 없음 · sz 없음) — 기본 문단
           스타일이 걸리지 않는다 · 200 씩                            body[5]
    """
    def page(width=12000, columns=1):
        return (ir0.Section(page=(ir0.Length(width, "twip"),
                                  ir0.Length(1000, "twip")),
                            columns=columns),)

    def spacing(**attrs):
        return {"pPr/spacing": ir0.Prop(attrs=tuple(sorted(
            (name, str(value)) for name, value in attrs.items())))}

    def para(height=None, style=ir0.ParaFormat(), default=False, text="가",
             numbering=None, **direct):
        props = {}
        if height is not None:
            props = spacing(line=height, lineRule="exact", **direct)
        run = ir0.Run(text=text, props={"rPr/sz": ir0.Prop(attrs=(("val",
                                                                   "20"),))})
        return ir0.Paragraph(inlines=(run,), props=props,
                             numbering=numbering,
                             style=ir0.StyleRef(format=style, default=default))

    def table(cell, row=None, style=""):
        props = {"trPr/trHeight": ir0.Prop(attrs=row)} if row else {}
        return ir0.Table(rows=(ir0.Row(cells=(ir0.Cell(blocks=(cell,)),),
                                       props=props),),
                         style=ir0.StyleRef(ident=style))

    def made(body, sections, **doc):
        labels = pipeline.run(ir0.Document(body=body, sections=sections,
                                           **doc))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    gap = ir0.ParaFormat(before=100, after=100)
    zero = ir0.ParaFormat(after=0)
    margin = ir0.TableStyle(ident="TN", default=True, props={
        "tblPr/tblCellMar": ir0.Prop(children=tuple(
            (side, ir0.Prop(attrs=(("type", "dxa"), ("w", "100"))))
            for side in ("top", "bottom")))})
    after = ir0.TableStyle(ident="TN", default=True,
                           props=spacing(after=200))
    levels = (ir0.NumDef(num_id="1", levels=(
        ir0.NumLevel(ilvl=0, ind=ir0.ParaFormat(left=1000)),)),)
    for tag, body, sections, doc, want in (
            ("Ⓐ", tuple(para(300, gap) for _ in range(4)), page(), {},
             ["body[2]"]),
            ("Ⓑ", tuple(para(300, gap, before=0, after=0) for _ in range(4)),
             page(), {}, ["body[3]"]),
            ("Ⓒ", tuple(para(300) for _ in range(4)), page(),
             {"para_defaults": ir0.ParaFormat(after=200)}, ["body[2]"]),
            ("Ⓓ", tuple(para(300, zero) for _ in range(4)), page(),
             {"para_defaults": ir0.ParaFormat(after=200)}, ["body[3]"]),
            ("Ⓔ", tuple(para(None, ir0.ParaFormat(line=600, line_rule="exact"))
                        for _ in range(4)), page(), {},
             ["body[1]", "body[2]", "body[3]"]),
            ("Ⓕ", (table(para(600), (("val", "300"),)), para(500)), page(),
             {}, ["body[1]"]),
            ("Ⓕ′", (table(para(600), (("hRule", "exact"), ("val", "300"))),
                    para(500)), page(), {}, []),
            ("Ⓖ", (table(para(400)), para(500)), page(),
             {"table_styles": (margin,)}, ["body[1]"]),
            ("Ⓗ", (table(para(400, zero, default=True)), para(500)), page(),
             {"table_styles": (after,)}, ["body[1]"]),
            ("Ⓗ′", (table(para(400, zero)), para(500)), page(),
             {"table_styles": (after,)}, []),
            ("Ⓘ", (para(400, text="가" * 10,
                         numbering=ir0.NumRef(num_id="1", level=0)),
                    para(400)), page(width=2000), {"numbering_defs": levels},
             ["body[1]"])):
        got = made(body, sections, **doc)
        if got != want:
            bad.append("증인 서식%s — 추정 경계가 %r 다 (기대 %r). **높이 "
                       "추정기는 문단 서식 선언의 층을 가까운 것부터 읽는다**"
                       % (tag, got, want))

    sz24 = '<w:rPr><w:sz w:val="24"/></w:rPr>'
    for tag, normal, style, want in (("Ⓙ", sz24, "", ["body[4]"]),
                                     ("Ⓙ′", "", "", ["body[5]"]),
                                     ("Ⓙ″", sz24, "Other", ["body[5]"])):
        got = _sized(normal, style)
        if got != want:
            bad.append("증인 서식%s — 추정 경계가 %r 다 (기대 %r). **런 · 문단 "
                       "스타일 사슬이 침묵하면 기본 문단 스타일의 글자 크기가 "
                       "문서 기본값보다 앞이다 — pStyle 없는 문단에만**"
                       % (tag, got, want))


def _sized(normal: str, style: str) -> list:
    """`witness_decl` Ⓙ 의 합성 `.docx` — 추정 경계(`B₁ ∖ B₀`)의 블록 열.

    문서 기본값은 sz 20 · 기본 문단 스타일 `Normal` 의 `w:rPr` 는 `normal` ·
    기본이 아닌 문단 스타일 `Other` 는 사슬도 크기도 없다. 문단 여섯은 "가" 한
    자이고 `style` 이 있으면 그 pStyle 을 단다. 쪽은 높이 1000 · 폭 12000 ·
    여백 0 이다.
    """
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    styles = (head + "<w:styles %s><w:docDefaults><w:rPrDefault><w:rPr>"
              '<w:sz w:val="20"/></w:rPr></w:rPrDefault></w:docDefaults>'
              '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
              '<w:name w:val="Normal"/>%s</w:style>'
              '<w:style w:type="paragraph" w:styleId="Other">'
              '<w:name w:val="Other"/></w:style></w:styles>' % (_W, normal))
    mark = ('<w:pPr><w:pStyle w:val="%s"/></w:pPr>' % style if style
            else "")
    body = ("<w:p>%s<w:r><w:t>가</w:t></w:r></w:p>" % mark) * 6 + (
        '<w:sectPr><w:pgSz w:w="12000" w:h="1000"/><w:pgMar w:top="0" '
        'w:right="0" w:bottom="0" w:left="0"/></w:sectPr>')
    path = os.path.join(_scratch(), "sized.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _TYPES)
        zf.writestr("_rels/.rels", _RELS)
        zf.writestr("word/styles.xml", styles)
        zf.writestr("word/document.xml",
                    head + "<w:document %s><w:body>%s</w:body></w:document>"
                    % (_W, body))
    labels = pipeline.run(parse.parse(path))
    key0 = {(b.block, b.inside) for b in labels.bounds0}
    key1 = {(b.block, b.inside) for b in labels.bounds1}
    return [block for block, _ in sorted(key1 - key0)]


def witness_glyph(bad: list) -> None:
    """합성 증인 — **하이퍼링크 · 인라인 `Sdt` 안 글자도 줄 폭에 든다** (F-96 · D-157).

    글자 폭은 문단 글자(`Paragraph.text`)와 같은 길로 센다 — 하이퍼링크의 런과
    인라인 `Sdt` 가 감싼 문단의 런도 줄을 채운다. 전에는 문단 직속 런만 셌다.

    쪽 높이 1000 · 쪽 폭 2000 twip. 글자는 "가"(전각 — 1 em) · 10pt 라 한 자가
    200 twip 이고 줄은 400(`lineRule="exact"`)이다. 첫 문단 뒤에 문단(400)
    하나를 둔다. 기댓값을 **글자로 적는다** (§6.5).

        ㉮ 런 "가"×5 + 하이퍼링크 안 "가"×10 — 3000 twip → 두 줄 800   body[1]
        ㉯ 런 "가"×5 + 인라인 Sdt 안 "가"×10 — 두 줄 800                body[1]
        ㉰ 대조 — 런 "가"×5 만 — 한 줄 400                             없음
    """
    size = {"rPr/sz": ir0.Prop(attrs=(("val", "20"),))}
    line = {"pPr/spacing": ir0.Prop(attrs=(("line", "400"),
                                           ("lineRule", "exact")))}
    page = (ir0.Section(page=(ir0.Length(2000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def run(count):
        return ir0.Run(text="가" * count, props=size)

    def para(*inlines):
        return ir0.Paragraph(inlines=inlines, props=line)

    def made(body):
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    for tag, first, want in (
            ("㉮", para(run(5), ir0.Hyperlink(children=(run(10),))),
             ["body[1]"]),
            ("㉯", para(run(5), ir0.Sdt(blocks=(ir0.Paragraph(
                inlines=(run(10),)),))), ["body[1]"]),
            ("㉰", para(run(5)), [])):
        got = made((first, para(run(1))))
        if got != want:
            bad.append("증인 글자%s — 추정 경계가 %r 다 (기대 %r). **하이퍼링크 · "
                       "인라인 Sdt 안 글자도 줄 폭에 든다**" % (tag, got, want))


def witness_floor(bad: list) -> None:
    """합성 증인 — **한 줄에는 글자가 하나 이상 놓인다** (F-159).

    들여쓰기(실효 `w:ind`)가 칸이나 단의 폭을 다 먹거나 글자 하나보다
    좁게 남겨도 줄은 글자 사이에서만 나뉜다 — 쓸 폭의 바닥은 그 문단에서
    가장 넓은 글자의 폭이다. 전에는 쓸 폭이 1 twip 으로 눌려 글자 폭(twip)
    만큼 줄을 셌다.

    쪽 높이 1000 · 쪽 폭 2000 twip · 줄은 400(`lineRule="exact"`). 첫 문단의
    글자는 모두 "가" 다 — 같은 글자라 폭이 글자 크기에 비례하므로, 바닥이
    걸린 문단의 줄 수는 글자 폭의 값(em 비율)과 상관없이 글자 수와 크기의
    비로 정해진다. 첫 문단 뒤에 문단(400) 하나를 둔다. 추정 경계는
    `B₁ ∖ B₀` 의 블록 열이다. 기댓값을 **글자로 적는다** (§6.5).

        ㉮ 들여쓰기 left 2000 — 쓸 폭 0 · "가"×2 (10pt) → 한 줄에 한 자 ·
           두 줄 800                                                 body[1]
        ㉯ 들여쓰기 left 1990 — 쓸 폭 10 · 글자 하나보다 좁다 · ㉮ 와 같다
                                                                     body[1]
        ㉰ ㉮ 의 들여쓰기 · "가" 10pt · 20pt · 10pt — 폭이 1 : 2 : 1 · 합 4 를
           가장 넓은 2 로 나눠 두 줄 800                               body[1]
        ㉱ 대조 — 들여쓰기 left 1000 · "가"×2 (10pt) — 쓸 폭이 두 자보다
           넓어 바닥이 걸리지 않는다 · 한 줄 400                        없음
        ㉲ 표 칸 — 격자 400 · 칸 여백 없음 · 칸 문단 들여쓰기 left 720(칸
           안 폭보다 크다) · "가"×2 (10pt) → 행이 두 줄 800              body[1]

    ㉰ 는 바닥이 **가장 넓은** 글자인지 본다 — 첫 글자나 가장 좁은 글자를
    바닥으로 두면 네 줄(1600)이라 첫 문단이 쪽을 넘는다. ㉲ 는 F-159 가 난
    자리의 꼴(칸 안 폭보다 큰 들여쓰기)이다 — 칸 문단도 같은 바닥을 받는다.
    """
    line = {"pPr/spacing": ir0.Prop(attrs=(("line", "400"),
                                           ("lineRule", "exact")))}
    page = (ir0.Section(page=(ir0.Length(2000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def run(count, half=20):
        return ir0.Run(text="가" * count,
                       props={"rPr/sz": ir0.Prop(attrs=(("val", str(half)),))})

    def para(*inlines, left=None):
        props = dict(line)
        if left is not None:
            props["pPr/ind"] = ir0.Prop(attrs=(("left", str(left)),))
        return ir0.Paragraph(inlines=inlines, props=props)

    def made(body):
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    def shown(blocks):
        # 첫 문단이 여러 쪽에 걸치면 그 안 경계가 많다 — 블록마다 수로 접는다
        counted = collections.Counter(blocks)
        return " · ".join(block if counted[block] == 1
                          else "%s×%d" % (block, counted[block])
                          for block in dict.fromkeys(blocks)) or "없음"

    for tag, first, want in (
            ("㉮", para(run(2), left=2000), ["body[1]"]),
            ("㉯", para(run(2), left=1990), ["body[1]"]),
            ("㉰", para(run(1), run(1, half=40), run(1), left=2000),
             ["body[1]"]),
            ("㉱", para(run(2), left=1000), []),
            ("㉲", ir0.Table(rows=(ir0.Row(cells=(ir0.Cell(
                blocks=(para(run(2), left=720),)),)),),
                grid=(ir0.Length(400, "twip"),)), ["body[1]"])):
        got = made((first, para(run(1))))
        if got != want:
            bad.append("증인 바닥%s — 추정 경계 %s (기대 %s). **한 줄에는 "
                       "글자가 하나 이상 놓인다 — 쓸 폭의 바닥은 그 문단에서 "
                       "가장 넓은 글자의 폭이다**"
                       % (tag, shown(got), shown(want)))


def witness_columns(bad: list) -> None:
    """합성 증인 — **다단 절은 한 쪽에 단 수만큼 들어간다** (F-108 · D-157).

    다단 절의 블록은 **단 폭**으로 줄을 센다(D-34). 그 높이를 한 단짜리 쪽에
    쌓으면 단이 둘일 때 쪽을 두 배로 쓴다 — 쪽에서 차지하는 높이는 단 수로
    나눈 값(올림)이다.

    쪽 높이 1000 · 쪽 폭 12000 twip. 문단 넷이 각각 500(`lineRule="exact"`)
    이라 합이 두 쪽 분량이다. 기댓값을 **글자로 적는다** (§6.5).

        ① 두 단 절 — 한 쪽에 두 쪽 분량이 든다          없음
        ② 대조 — 한 단 절 — 두 개씩 한 쪽               body[2]
    """
    line = {"pPr/spacing": ir0.Prop(attrs=(("line", "500"),
                                           ("lineRule", "exact")))}
    body = tuple(ir0.Paragraph(inlines=(ir0.Run(text="가"),), props=line)
                 for _ in range(4))

    def made(columns):
        page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                                  ir0.Length(1000, "twip")),
                            columns=columns),)
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    for tag, columns, want in (("①", 2, []), ("②", 1, ["body[2]"])):
        got = made(columns)
        if got != want:
            bad.append("증인 다단%s — 추정 경계가 %r 다 (기대 %r). **다단 절은 "
                       "한 쪽에 단 수만큼 들어간다**" % (tag, got, want))


def witness_atleast(bad: list) -> None:
    """합성 증인 — **`lineRule="atLeast"` 는 최소값이다** (F-109 · D-157).

    `atLeast` 의 `line` 이 글자 크기의 한 줄보다 작으면 한 줄이 이긴다.
    `exact` 는 그대로다 — 최소값이 아니다. 전에는 `atLeast` 를 `exact` 와 같이
    읽어 `line="0"` 이면 줄 높이가 1 twip 이었다.

    쪽 높이 1000 · 쪽 폭 12000 twip. 글자는 10pt 라 한 줄이 200 twip 이다.
    기댓값을 **글자로 적는다** (§6.5).

        ① atLeast 0 · 문단 여섯 — 한 줄 200 씩               body[5]
        ② atLeast 600 · 문단 셋 — 600 씩(한 줄보다 크다)     body[1] · body[2]
        ③ 대조 — exact 100 · 문단 여섯 — 100 씩              없음
    """
    size = {"rPr/sz": ir0.Prop(attrs=(("val", "20"),))}
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)

    def made(line, rule, count):
        spacing = {"pPr/spacing": ir0.Prop(attrs=(("line", str(line)),
                                                  ("lineRule", rule)))}
        body = tuple(ir0.Paragraph(inlines=(ir0.Run(text="가", props=size),),
                                   props=spacing) for _ in range(count))
        labels = pipeline.run(ir0.Document(body=body, sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    for tag, line, rule, count, want in (
            ("①", 0, "atLeast", 6, ["body[5]"]),
            ("②", 600, "atLeast", 3, ["body[1]", "body[2]"]),
            ("③", 100, "exact", 6, [])):
        got = made(line, rule, count)
        if got != want:
            bad.append("증인 최소%s — 추정 경계가 %r 다 (기대 %r). **atLeast 는 "
                       "최소값이다 — 한 줄보다 작으면 한 줄**"
                       % (tag, got, want))


# ── 합성 `.docx` — 제품 전체(`convert`)로 돌리는 증인이 쓴다 ─────────────────

_W = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/"
_PIC_NS = ('xmlns:wp="http://schemas.openxmlformats.org/drawingml/2006/'
           'wordprocessingDrawing" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
           'xmlns:pic="http://schemas.openxmlformats.org/drawingml/2006/'
           'picture" '
           'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/'
           'relationships"')
_TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
          '<Types xmlns="http://schemas.openxmlformats.org/package/2006/'
          'content-types"><Default Extension="xml" ContentType='
          '"application/xml"/><Override PartName="/word/document.xml" '
          'ContentType="application/vnd.openxmlformats-officedocument.'
          'wordprocessingml.document.main+xml"/></Types>')
_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
         '2006/relationships"><Relationship Id="rId1" Type="%sofficeDocument"'
         ' Target="word/document.xml"/></Relationships>' % _REL)
# 그림 관계 하나 — `rPic1` 이 `media/image1.png` 다
_PIC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
             '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
             '2006/relationships"><Relationship Id="rPic1" Type="%simage" '
             'Target="media/image1.png"/></Relationships>' % _REL)
# 목록 넷 — 글머리(수준 0 · 1 · 2) · 번호 `%1.` · 번호 `[%1]`(D-137 — GFM 표지가
# 아니다) · 글머리 하나 더(`numId=4` — `numId=1` 과 이웃하면 다른 목록이다)
_LIST_NUMBERING = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<w:numbering %s>'
    '<w:abstractNum w:abstractNumId="0">'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="•"/></w:lvl>'
    '<w:lvl w:ilvl="1"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="◦"/></w:lvl>'
    '<w:lvl w:ilvl="2"><w:start w:val="1"/><w:numFmt w:val="bullet"/>'
    '<w:lvlText w:val="▪"/></w:lvl></w:abstractNum>'
    '<w:abstractNum w:abstractNumId="1">'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="%%1."/></w:lvl></w:abstractNum>'
    '<w:abstractNum w:abstractNumId="2">'
    '<w:lvl w:ilvl="0"><w:start w:val="1"/><w:numFmt w:val="decimal"/>'
    '<w:lvlText w:val="[%%1]"/></w:lvl></w:abstractNum>'
    '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num>'
    '<w:num w:numId="2"><w:abstractNumId w:val="1"/></w:num>'
    '<w:num w:numId="3"><w:abstractNumId w:val="2"/></w:num>'
    '<w:num w:numId="4"><w:abstractNumId w:val="0"/></w:num>'
    '</w:numbering>' % _W)


def _scratch() -> str:
    """증인 `.docx` 를 쓸 임시 디렉터리. **부를 때마다 새로** 만들고 실행이
    끝나면 지운다 — 고정 자리에 쓰면 검사 모음 두 벌을 함께 돌릴 때 서로의
    파일을 덮는다 (`invariants._scratch` 와 같은 까닭)."""
    where = tempfile.mkdtemp(prefix="w2m_pages_")
    atexit.register(shutil.rmtree, where, True)
    return where


def _w_para(text: str = "", page: bool = False, level=None, num: int = 0,
            picture: bool = False) -> str:
    """문단 하나. `page` 면 `pageBreakBefore` 를 선언한다 — P₀ 의 schema
    경계라 이 문단이 새 쪽을 연다. `level` 을 주면 `numId=num` 의 목록 항목.
    `picture` 면 글자 뒤에 그림 런(`rPic1`)을 둔다."""
    props = ("<w:pageBreakBefore/>" if page else "") + (
        '<w:numPr><w:ilvl w:val="%d"/><w:numId w:val="%d"/></w:numPr>'
        % (level, num) if level is not None else "")
    runs = ('<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % text
            if text else "")
    if picture:
        runs += ('<w:r><w:drawing><wp:inline %s><wp:extent cx="9525" '
                 'cy="9525"/><wp:docPr id="1" name="그림 1"/><a:graphic>'
                 '<a:graphicData uri="http://schemas.openxmlformats.org/'
                 'drawingml/2006/picture"><pic:pic><pic:blipFill>'
                 '<a:blip r:embed="rPic1"/></pic:blipFill></pic:pic>'
                 '</a:graphicData></a:graphic></wp:inline></w:drawing>'
                 '</w:r>' % _PIC_NS)
    return ("<w:p>" + ("<w:pPr>%s</w:pPr>" % props if props else "") + runs
            + "</w:p>")


def _docx_text(body: str, numbering: str = "", picture: bool = False,
               styles: str = "") -> str:
    """본문 XML 로 `.docx` 를 임시 자리에 쓰고 **제품 전체로** 변환한 글."""
    path = os.path.join(_scratch(), "witness.docx")
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("[Content_Types].xml", _TYPES)
        zf.writestr("_rels/.rels", _RELS)
        if numbering:
            zf.writestr("word/numbering.xml", numbering)
        if styles:
            zf.writestr("word/styles.xml", styles)
        if picture:
            zf.writestr("word/_rels/document.xml.rels", _PIC_RELS)
            zf.writestr("word/media/image1.png", b"\x89PNG\r\n\x1a\n\x01")
        zf.writestr("word/document.xml",
                    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                    "<w:document %s><w:body>%s</w:body></w:document>"
                    % (_W, body))
    return convert(path)[0]


def witness_before(bad: list) -> None:
    """합성 증인 — **칸 폭은 `gridBefore` 뒤의 격자 열에서 읽는다** (F-50 · D-51).

    칸 폭은 그 칸이 덮는 격자 열의 `w:tblGrid/w:gridCol` 을 더한 것이다. 행이
    `w:gridBefore` 로 앞쪽 격자 칸을 비우면 첫 칸은 그 뒤 열에서 시작한다 —
    전에는 열 커서가 0 에서 시작해 비운 칸의 폭을 읽었다.

    쪽 높이 1000 · 쪽 폭 12000 twip. 격자는 두 열(2000 · 10000)이고 행 하나에
    칸 하나다. 칸 글자는 "가"×20(10pt — 4000 twip) · 줄 400
    (`lineRule="exact"`) · 칸 여백 0. 표 뒤에 문단(500) 하나를 둔다. 기댓값을
    **글자로 적는다** (§6.5).

        ㈎ `gridBefore=1` — 칸이 둘째 열(10000) · 한 줄 400 · 합 900   없음
        ㈏ 대조 — `gridBefore` 없음 · 칸이 첫 열(2000) · 두 줄 800 ·
           합 1300                                                   body[1]
    """
    size = {"rPr/sz": ir0.Prop(attrs=(("val", "20"),))}
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)
    columns = (ir0.Length(2000, "twip"), ir0.Length(10000, "twip"))

    def para(text, line):
        spacing = {"pPr/spacing": ir0.Prop(attrs=(("line", str(line)),
                                                  ("lineRule", "exact")))}
        return ir0.Paragraph(inlines=(ir0.Run(text=text, props=size),),
                             props=spacing)

    def made(row_props):
        table = ir0.Table(grid=columns, rows=(ir0.Row(
            cells=(ir0.Cell(blocks=(para("가" * 20, 400),)),),
            props=row_props),))
        labels = pipeline.run(ir0.Document(body=(table, para("가", 500)),
                                           sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    before = {"trPr/gridBefore": ir0.Prop(attrs=(("val", "1"),))}
    for tag, row_props, want in (("㈎", before, []),
                                 ("㈏", {}, ["body[1]"])):
        got = made(row_props)
        if got != want:
            bad.append("증인 앞칸%s — 추정 경계가 %r 다 (기대 %r). **칸 폭은 "
                       "`gridBefore` 뒤의 격자 열에서 읽는다**"
                       % (tag, got, want))


def witness_merge(bad: list) -> None:
    """합성 증인 — **세로 병합 칸은 덮는 행들의 자리를 함께 쓴다** (F-161).

    `w:vMerge` 로 병합을 여는 칸(`restart` — 아래 R)과 그 아래 같은 격자
    자리에서 잇는 칸(`continue` — 아래 C)은 여러 행에 걸친 한 칸이다
    (ECMA-376 §17.4.85). R 의 내용 높이를 그 행 하나에 싣지 않는다 — 덮는
    행 높이의 합이 모자랄 때만 그만큼을 병합의 마지막 행에 더하고, 그 행이
    `hRule="exact"` 면 더하지 않는다. 병합 안의 C 는 따로 세지 않고 앞에 연
    병합이 없는 C 는 보통 칸이다. 전에는 R 의 내용이 그 행의 높이가 되고
    덮는 행들이 제 칸 높이를 또 더했다.

    쪽 높이 1000 · 쪽 폭 12000 twip. 표는 두 열(격자 2000 · 2000)이고 칸
    여백 0 이다. R · C 는 첫 열이고 둘째 열은 행마다 문단(200) 하나다. 칸
    문단은 "가" 한 자(10pt) · 빈 문단은 글자 없음이고 줄은
    `lineRule="exact"`(괄호 안 수)다. C 는 빈 문단(200) 하나를 가진다. 표 뒤에
    문단(300) 하나를 둔다. 추정 경계는 `B₁ ∖ B₀` 의 블록 열이다. 기댓값을
    **글자로 적는다** (§6.5).

        ㉮ 행 셋 — R 문단(200) 셋 · C 둘. 덮는 행 200 · 200 · 200 의 합이
           R 의 내용 600 과 같다 → 표 600 · 합 900                      없음
        ㉯ 행 둘 — R 문단(200) 넷 · C 하나. 덮는 행의 합 400 < R 의 내용
           800 → 마지막 행이 400 늘어 표 800 · 합 1100                body[1]
        ㉰ ㉯ 의 마지막 행이 `trHeight` 200 `hRule="exact"` — 늘지 않는다 →
           표 400 · 합 700                                            없음
        ㉱ ㉯ 의 첫 행(R 의 행)이 `trHeight` 200 `hRule="exact"` — R 은 그래도
           병합을 연다 → 마지막 행이 400 늘어 표 800 · 합 1100         body[1]
        ㉲ ㉮ 의 C 가 빈 문단(400) — 병합 안의 C 는 세지 않는다 → 표 600 ·
           합 900                                                     없음
        ㉳ 행 하나 — 첫 열이 앞에 연 병합이 없는 C · 문단(200) 넷 → 보통
           칸이다 · 표 800 · 합 1100                                  body[1]
        ㉴ 대조 — ㉮ 에서 병합 선언을 뺀다 → 행 600 · 200 · 200 · 표 1000 ·
           합 1300                                                    body[1]
        ㉵ 행 셋 — 첫 열 R 문단(200) 셋이 세 행을, 둘째 열 R 문단(200) 둘이
           두 행을 덮는다(셋째 행의 둘째 열은 보통 칸 문단(200)). 마지막
           행이 위인 병합부터 더한다 — 둘째 열 병합이 둘째 행을 400 늘리면
           첫 열 병합이 덮는 행 0 · 400 · 200 의 합이 그 내용 600 과 같다 →
           표 600 · 합 900                                            없음

    ㉵ 는 모자란 몫을 더하는 차례를 본다 — 차례를 뒤집으면 첫 열 병합이 셋째
    행을 600 으로 늘린 뒤 둘째 열 병합이 둘째 행을 400 늘려 표가 1000 이다.
    """
    size = {"rPr/sz": ir0.Prop(attrs=(("val", "20"),))}
    page = (ir0.Section(page=(ir0.Length(12000, "twip"),
                              ir0.Length(1000, "twip"))),)
    columns = (ir0.Length(2000, "twip"), ir0.Length(2000, "twip"))

    def para(line, text="가"):
        spacing = {"pPr/spacing": ir0.Prop(attrs=(("line", str(line)),
                                                  ("lineRule", "exact")))}
        runs = (ir0.Run(text=text, props=size),) if text else ()
        return ir0.Paragraph(inlines=runs, props=spacing)

    def cell(merge, count, line=200, text="가"):
        return ir0.Cell(blocks=tuple(para(line, text) for _ in range(count)),
                        v_merge=merge)

    def row(first, exact=0, second=None):
        props = ({"trPr/trHeight": ir0.Prop(attrs=(("hRule", "exact"),
                                                   ("val", str(exact))))}
                 if exact else {})
        return ir0.Row(cells=(first, second if second is not None
                              else cell("", 1)), props=props)

    def made(rows):
        table = ir0.Table(grid=columns, rows=rows)
        labels = pipeline.run(ir0.Document(body=(table, para(300)),
                                           sections=page))
        key0 = {(b.block, b.inside) for b in labels.bounds0}
        key1 = {(b.block, b.inside) for b in labels.bounds1}
        return [block for block, _ in sorted(key1 - key0)]

    three = cell("restart", 3)
    four = cell("restart", 4)
    blank = cell("continue", 1, text="")
    for tag, rows, want in (
            ("㉮", (row(three), row(blank), row(blank)), []),
            ("㉯", (row(four), row(blank)), ["body[1]"]),
            ("㉰", (row(four), row(blank, exact=200)), []),
            ("㉱", (row(four, exact=200), row(blank)), ["body[1]"]),
            ("㉲", (row(three), row(cell("continue", 1, 400, "")),
                    row(cell("continue", 1, 400, ""))), []),
            ("㉳", (row(cell("continue", 4)),), ["body[1]"]),
            ("㉴", (row(cell("", 3)), row(cell("", 1, text="")),
                    row(cell("", 1, text=""))), ["body[1]"]),
            ("㉵", (row(three, second=cell("restart", 2)),
                    row(blank, second=blank), row(blank)), [])):
        got = made(rows)
        if got != want:
            bad.append("증인 병합%s — 추정 경계 %s (기대 %s). **세로 병합 칸은 "
                       "덮는 행들의 자리를 함께 쓴다 — 모자란 만큼만 마지막 "
                       "행에 더한다**" % (tag, " · ".join(got) or "없음",
                                          " · ".join(want) or "없음"))


def witness_lists(bad: list) -> None:
    """합성 증인 — **맨 위 목록의 가운데 항목이 쪽을 열면 그 항목에서 목록을
    끊는다** (D-160 · F-66).

    쪽을 여는 블록이 **IR₁ 트리에서 맨 위 목록의 직속 가운데 항목**이고 글자
    문단이면 그 항목 앞에서 목록을 닫고 쪽 표지 줄을 단독 줄로 낸 뒤 같은
    목록을 잇는다 — 번호 목록은 제 번호부터다. **트리의 하위 묶음 항목은 끊지
    않는다** — 끊으면 표지 줄 뒤의 하위 목록이 맨 위로 올라가 들여쓰기가
    깨진다(사용자 결정 · 그 쪽은 표지가 없다). 수준(ilvl)은 보지 않는다 — 목록이
    수준 1 이상에서 시작해도 트리 맨 위 직속 항목은 출력에서 0열이라 그
    까닭이 걸리지 않는다(감독 결정 2026-12-14). 글자 없는 항목도 끊지 않는다.
    첫 항목이 쪽을 열면 전처럼 목록 앞이다.

    쪽 경계는 항목 문단의 `pageBreakBefore` 선언이다. 절이 없어 쪽 기하가
    없으므로 P₁ 은 경계를 더하지 않는다. 기댓값은 출력 전체를 **글자로
    적는다** (§6.5).

        ⓐ 글머리 셋 · 둘째가 쪽을 연다              둘째 앞에서 끊는다
        ⓑ 번호 `%1.` 셋 · 셋째가 쪽을 연다          뒤 목록이 `3.` 부터
        ⓒ 번호 `[%1]` 둘 · 둘째가 쪽을 연다         `- [2] …` 로 잇는다 (D-137)
        ⓓ 수준 0 · 1 · 0 · 하위 묶음의 머리(수준 1)가 쪽을 연다
                                                  끊지 않는다 · 표지 없음
        ⓔ 문단 · 글머리 둘 · 첫 항목이 쪽을 연다     목록 앞 (전과 같다)
        ⓕ 수준 0 · 1 · 1 · 0 · 하위 묶음의 가운데(셋째)가 쪽을 연다
                                                  끊지 않는다 · 표지 없음
        ⓖ 그림만 든 가운데 항목이 쪽을 연다          끊지 않는다 · 표지 없음
        ⓗ 글머리 목록 뒤 글머리 목록(`*` 를 받는다) · 그 둘째 항목이 쪽을
           연다                                    뒤 조각도 `*` 다
        ⓘ 수준 1 · 2 · 1 · 셋째(트리 맨 위 직속 · 수준 1)가 쪽을 연다
                                                  셋째 앞에서 끊는다 — 하위
                                                  목록 `나` 는 부모에 붙은 채

    ⓓⓕ 가 트리 하위 항목을 끊지 않음을, ⓘ 가 수준이 아니라 트리 깊이로
    가름을 지킨다 — 수준으로 가르면 ⓘ 에서 끊지 않는다.

    ⓗ 는 D-147(이웃 글머리 목록의 번갈아 쓰기)과의 자리다. 끊은 조각은 한
    목록이므로 그 목록이 받은 표지를 함께 가진다 — 끊은 뒤에 번갈아 쓰면 뒤
    조각이 쪽 표지 뒤라 `-` 로 돌아가 항목 줄의 글자가 바뀐다. ⓐⓒ 의 뒤 조각이
    `-` 인 것은 앞 조각이 `-` 이기 때문이다.
    """
    head = "머리 문단이다."
    for tag, body, picture, want in (
            ("ⓐ", _w_para("가", level=0, num=1)
             + _w_para("나", page=True, level=0, num=1)
             + _w_para("다", level=0, num=1), False,
             "[Page_1]\n\n- 가\n\n[Page_2]\n\n- 나\n- 다\n"),
            ("ⓑ", _w_para("가", level=0, num=2)
             + _w_para("나", level=0, num=2)
             + _w_para("다", page=True, level=0, num=2), False,
             "[Page_1]\n\n1. 가\n2. 나\n\n[Page_2]\n\n3. 다\n"),
            ("ⓒ", _w_para("가", level=0, num=3)
             + _w_para("나", page=True, level=0, num=3), False,
             "[Page_1]\n\n- [1] 가\n\n[Page_2]\n\n- [2] 나\n"),
            ("ⓓ", _w_para("가", level=0, num=1)
             + _w_para("나", page=True, level=1, num=1)
             + _w_para("다", level=0, num=1), False,
             "[Page_1]\n\n- 가\n  - 나\n- 다\n"),
            ("ⓔ", _w_para(head) + _w_para("가", page=True, level=0, num=1)
             + _w_para("나", level=0, num=1), False,
             "[Page_1]\n\n%s\n\n[Page_2]\n\n- 가\n- 나\n" % head),
            ("ⓕ", _w_para("가", level=0, num=1)
             + _w_para("나", level=1, num=1)
             + _w_para("다", page=True, level=1, num=1)
             + _w_para("라", level=0, num=1), False,
             "[Page_1]\n\n- 가\n  - 나\n  - 다\n- 라\n"),
            ("ⓖ", _w_para("가", level=0, num=1)
             + _w_para(page=True, level=0, num=1, picture=True)
             + _w_para("다", level=0, num=1), True,
             "[Page_1]\n\n- 가\n- ![](media/img001.png)\n- 다\n"),
            ("ⓗ", _w_para("가", level=0, num=1)
             + _w_para("나", level=0, num=4)
             + _w_para("다", page=True, level=0, num=4), False,
             "[Page_1]\n\n- 가\n\n* 나\n\n[Page_2]\n\n* 다\n"),
            ("ⓘ", _w_para("가", level=1, num=1)
             + _w_para("나", level=2, num=1)
             + _w_para("다", page=True, level=1, num=1), False,
             "[Page_1]\n\n- 가\n  - 나\n\n[Page_2]\n\n- 다\n")):
        got = _docx_text(body, _LIST_NUMBERING, picture)
        if got != want:
            bad.append("증인 목록%s — 출력이 %r 다 (기대 %r). **맨 위 목록의 "
                       "가운데 글자 항목이 쪽을 열면 그 항목에서 목록을 "
                       "끊는다 — 하위 항목 · 글자 없는 항목은 끊지 않는다**"
                       % (tag, got, want))


_CAPTION_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                   '<w:styles %s><w:style w:styleId="Caption">'
                   '<w:name w:val="caption"/></w:style></w:styles>' % _W)
# 쪽 나눔 런 — 문단 끝에 두면 **다음 블록**이 새 쪽을 연다(뒤에 글자가 없다)
_BREAK = '<w:r><w:br w:type="page"/></w:r>'
# 캐시 런 — Word 가 그 자리에서 쪽을 넘겼다고 적은 관측. 칸 안에서도 경계다
_CACHE = '<w:r><w:lastRenderedPageBreak/></w:r>'


def _w_caption(text: str, page: bool = False, tail: str = "") -> str:
    """`Caption` 스타일 문단. `tail` 은 글자 뒤에 둘 런이다."""
    props = "<w:pPr><w:pStyle w:val=\"Caption\"/>%s</w:pPr>" % (
        "<w:pageBreakBefore/>" if page else "")
    return ("<w:p>" + props + '<w:r><w:t xml:space="preserve">%s</w:t></w:r>'
            % text + tail + "</w:p>")


def _w_table(spans: bool) -> str:
    """선이 있는 2×2 표(D-91 — 표로 남는다). `spans` 면 둘째 행 둘째 칸 글자
    **가운데** 캐시가 있다 — 표가 두 쪽에 걸친다. 칸 안의 `w:br page` 로는
    걸치지 않는다 — 쪽 경계가 아니다 (F-160)."""
    line = '<w:%s w:val="single" w:sz="4" w:space="0" w:color="auto"/>'
    borders = ("<w:tblBorders>" + "".join(line % side for side in (
        "top", "left", "bottom", "right", "insideH", "insideV"))
        + "</w:tblBorders>")

    def cell(*runs):
        return "<w:tc><w:p>%s</w:p></w:tc>" % "".join(
            '<w:r><w:t xml:space="preserve">%s</w:t></w:r>' % run
            if run != _CACHE else run for run in runs)
    last = cell("라", _CACHE, "마") if spans else cell("라")
    return ("<w:tbl><w:tblPr>" + borders + "</w:tblPr><w:tblGrid>"
            + '<w:gridCol w:w="2000"/>' * 2 + "</w:tblGrid>"
            + "<w:tr>" + cell("가") + cell("나") + "</w:tr>"
            + "<w:tr>" + cell("다") + last + "</w:tr></w:tbl>")


def _shape(text: str) -> list:
    """출력을 **쪽 표지 · 캡션 · 표의 차례**로 접는다 — 빈 줄을 빼고, 표 한
    덩이(`|` 로 시작하는 줄들)를 `<표>` 한 줄로. 표 칸의 꼴은 이 증인이 보는
    것이 아니다."""
    out = []
    for line in text.split("\n"):
        if not line.strip():
            continue
        if line.startswith("|"):
            if out and out[-1] == "<표>":
                continue
            line = "<표>"
        out.append(line)
    return out


def witness_bundle(bad: list) -> None:
    """합성 증인 — **캡션과 표의 묶음은 쪽 표지 하나다** (F-112).

    표 앞에 나가는 캡션(원래 표 위에 있던 것과 M2′ 가 표 아래에서 옮긴 것)과
    표가 **둘 다 쪽을 열면** 묶음 앞에 표지 하나를 낸다 — 두 블록 가운데 앞
    쪽부터 뒤 블록의 끝 쪽까지다. 전에는 표의 표지를 캡션 앞에 내고 캡션의
    표지를 그 뒤에 내서, 캡션이 앞 쪽이면 표지 차례가 줄었다(㉮ 의 꼴이면
    `[Page_3-4]` 다음 `[Page_2]`). 한 블록만 쪽을 열면 지금 그대로다 —
    앞 블록의 쪽은 이미 앞에서 표지를 받았으므로 범위에 넣을 수 없다.

    쪽 경계는 `pageBreakBefore` · 문단 끝 `w:br page`(다음 블록을 연다) · 칸
    글자 가운데 캐시(표 안 경계 — 표가 걸친다 · 칸 안 `w:br page` 는 경계가
    아니다 — F-160)다. 기하가 없어 P₁ 은 더하지 않는다. 기댓값은 쪽 표지 ·
    캡션 · 표의 차례를 **글자로 적는다**.

        ㉮ 캡션(2쪽을 연다 · 끝에 나눔) · 표(3쪽을 연다 · 3~4쪽) · 문단
             [Page_2-4] · 캡션 · 표 · [Page_4] · 문단
        ㉯ 문단(끝에 나눔) · 표(2쪽을 연다 · 2~3쪽) · 캡션(4쪽을 연다) · 문단
           캡션은 M2′ 가 표 위로 옮긴다
             [Page_2-4] · 캡션 · 표 · 문단
        ㉰ 캡션(1쪽 · 끝에 나눔) · 표(2쪽을 연다 · 2~3쪽) · 문단 — 표만 연다
             [Page_2-3] · 캡션 · 표 · [Page_3] · 문단     (지금 그대로)
    """
    head, tail, name = "머리 문단이다.", "끝 문단이다.", "표 1. 측정값"
    shown = "**%s**" % name
    for tag, body, want in (
            ("㉮", _w_para(head) + _w_caption(name, page=True, tail=_BREAK)
             + _w_table(True) + _w_para(tail),
             ["[Page_1]", head, "[Page_2-4]", shown, "<표>", "[Page_4]",
              tail]),
            ("㉯", "<w:p><w:r><w:t>%s</w:t></w:r>%s</w:p>" % (head, _BREAK)
             + _w_table(True) + _w_caption(name, page=True) + _w_para(tail),
             ["[Page_1]", head, "[Page_2-4]", shown, "<표>", tail]),
            ("㉰", _w_para(head) + _w_caption(name, tail=_BREAK)
             + _w_table(True) + _w_para(tail),
             ["[Page_1]", head, "[Page_2-3]", shown, "<표>", "[Page_3]",
              tail])):
        got = _shape(_docx_text(body, styles=_CAPTION_STYLES))
        if got != want:
            bad.append("증인 묶음%s — 차례가 %r 다 (기대 %r). **캡션과 표가 "
                       "둘 다 쪽을 열면 묶음 앞에 표지 하나 — 앞 쪽부터 뒤 "
                       "블록의 끝 쪽까지**" % (tag, got, want))


def _w_sdt(inner: str) -> str:
    """블록 자리의 `w:sdt` 하나 — 안에 블록들을 담는다."""
    return "<w:sdt><w:sdtPr/><w:sdtContent>%s</w:sdtContent></w:sdt>" % inner


def witness_sdt(bad: list) -> None:
    """합성 증인 — **블록 `Sdt` 도 쪽 표지를 낸다** (F-113 · D-108).

    블록 `w:sdt`(목차 등)는 본문의 블록 하나라 쪽 라벨이 `body[N]` 에 붙는데,
    IR₁ 에는 그 경로의 노드가 없고 안쪽 블록(`body[N]sdt[k]`)만 있다. 전에는
    그래서 `Sdt` 가 연 쪽의 표지와 걸친 쪽의 범위 표지가 사라졌다. 표지는 그
    `Sdt` 의 **안쪽 첫 노드**가 낸다 — 다른 블록과 같은 규칙이다.

    쪽 경계는 문단 끝 `w:br page`(다음 블록을 연다)와 `Sdt` 안 문단 글자
    가운데 `w:br page`(블록 안 경계 — `Sdt` 가 걸친다)다. 기댓값은 빈 줄을 뺀
    출력 줄을 **글자로 적는다**.

        ㉠ 문단(끝에 나눔) · Sdt[가 · 나(가운데 나눔)다 · 라] · 문단
             [Page_2-3] 이 `가` 앞 · 끝 문단은 [Page_3]
        ㉡ Sdt[가 · 나] 가 문서 첫 블록 · 문단      [Page_1] 이 `가` 앞
        ㉢ Sdt[Sdt[가] · 나] 가 문서 첫 블록 · 문단  [Page_1] 이 `가` 앞
    """
    head, tail = "머리 문단이다.", "끝 문단이다."
    inside = ('<w:p><w:r><w:t>나</w:t></w:r>%s<w:r><w:t>다</w:t></w:r></w:p>'
              % _BREAK)
    for tag, body, want in (
            ("㉠", "<w:p><w:r><w:t>%s</w:t></w:r>%s</w:p>" % (head, _BREAK)
             + _w_sdt(_w_para("가") + inside + _w_para("라")) + _w_para(tail),
             ["[Page_1]", head, "[Page_2-3]", "가", "나다", "라", "[Page_3]",
              tail]),
            ("㉡", _w_sdt(_w_para("가") + _w_para("나")) + _w_para(tail),
             ["[Page_1]", "가", "나", tail]),
            ("㉢", _w_sdt(_w_sdt(_w_para("가")) + _w_para("나"))
             + _w_para(tail),
             ["[Page_1]", "가", "나", tail])):
        got = [line for line in _docx_text(body).split("\n") if line.strip()]
        if got != want:
            bad.append("증인 Sdt%s — 줄이 %r 다 (기대 %r). **블록 `Sdt` 가 연 "
                       "쪽 · 걸친 쪽의 표지는 그 안쪽 첫 노드가 낸다**"
                       % (tag, got, want))


def witness_lead(bad: list) -> None:
    """합성 증인 — **문단 머리의 쪽 나눔과 그 뒤 캐시는 한 넘김이다** (F-132).

    글자 앞의 `w:br type="page"` 는 뒤에 글자가 있어 블록 안 경계로 가고, 같은
    자리(글자 자리 0)의 캐시는 블록 머리 경계로 간다. Word 는 나눔이 연 쪽의 첫
    글자 앞에 캐시를 적으므로 둘은 **같은 넘김의 기록**이다 — 따로 세면 한 번의
    넘김이 두 쪽이 된다. 첫 글자 앞 나눔 수를 L, 머리로 가는 캐시 수를 C₀ 라
    하면 **1 ≤ C₀ ≤ L 일 때 나눔 하나를 머리 경계의 원천으로 접는다.** C₀ > L
    이면 캐시 하나는 나눔 앞의 자연 넘김이라 접지 않는다. 캐시가 없으면
    그대로다. 머리에 선언(절 경계 · `pageBreakBefore` · 앞 블록 끝 나눔)이
    이미 있으면 접지 않는다 — 그 캐시는 그 선언의 기록이고 선언 둘은 넘김
    둘이다. 표 칸 안의 나눔은 쪽 경계가 아니다 (F-160) — 표 첫 칸 머리의 이
    꼴은 접을 나눔이 없고 캐시 하나가 머리 경계다(ⓕ).

    본문은 글자 문단 · 가운데 블록 · 글자 문단이다. 기하가 없어 P₁ 은 더하지
    않는다. 기댓값을 **글자로 적는다** (§6.5) — 경계는 `(블록, 안, 여는 쪽,
    원천)` · 블록 쪽은 `(쪽, 범위)` 다.

        ⓐ [나눔][캐시][글자]                  경계 1 — body[1] 머리 · 2쪽 ·
                                              선언 + 캐시 · 뒤 문단 2쪽
        ⓑ [캐시][나눔][캐시][글자] C₀ 2 · L 1    경계 2 — 머리 2쪽 · 안 3쪽
        ⓒ [나눔][나눔][캐시][글자] L 2 · C₀ 1    경계 2 — 머리(선언 + 캐시)
                                              2쪽 · 안 3쪽
        ⓓ [나눔][글자] 캐시 없음               경계 1 — 안 · 2쪽
        ⓔ 절 경계가 연 [나눔][캐시][글자]        경계 2 — 머리(절 + 캐시)
                                              2쪽 · 안 3쪽
        ⓕ 표 첫 칸의 [나눔][캐시][글자]         경계 1 — 머리 · 2쪽 · 캐시

    ⓐ 는 합성 `.docx` 로 제품 전체도 지난다 — 그 문단의 표지가 `[Page_2]`
    하나이고 범위 표지가 없으며 뒤 문단은 표지 없이 2쪽에 남는다.
    """
    text, br = ir0.Run(text="가"), ir0.Break(kind="page")

    def para(*inlines, marks=()):
        return ir0.Paragraph(inlines=inlines or (text,), page_marks=marks)

    def made(middle, sections=()):
        """가운데 블록 → (경계 열, 블록마다 (쪽, 범위))."""
        marks, bounds = _pages.label(ir0.Document(
            body=(para(), middle, para()), sections=sections))
        return ([(b.block, b.inside, b.page, b.sources) for b in bounds],
                [(m.page, m.span) for m in marks])

    both = ('br type="page"', "page_marks[0]")
    cache, declared = ("page_marks[0]",), ('br type="page"',)
    joined = ir0.Table(rows=(ir0.Row(cells=(ir0.Cell(
        blocks=(para(br, text, marks=(0,)),)),)),))
    section = (ir0.Section(at=0, kind="nextPage"),
               ir0.Section(at=-1, kind="nextPage"))
    for tag, middle, sections, want, pages in (
            ("ⓐ", para(br, text, marks=(0,)), (),
             [("body[1]", 0, 2, both)],
             [(1, (1, 1)), (2, (2, 2)), (2, (2, 2))]),
            ("ⓑ", para(br, text, marks=(0, 0)), (),
             [("body[1]", 0, 2, cache), ("body[1]", 1, 3, declared)],
             [(1, (1, 1)), (2, (2, 3)), (3, (3, 3))]),
            ("ⓒ", para(br, br, text, marks=(0,)), (),
             [("body[1]", 0, 2, both), ("body[1]", 1, 3, declared)],
             [(1, (1, 1)), (2, (2, 3)), (3, (3, 3))]),
            ("ⓓ", para(br, text), (),
             [("body[1]", 1, 2, declared)],
             [(1, (1, 1)), (1, (1, 2)), (2, (2, 2))]),
            ("ⓔ", para(br, text, marks=(0,)), section,
             [("body[1]", 0, 2, ("page_marks[0]", "sectPr@0→-1 nextPage")),
              ("body[1]", 1, 3, declared)],
             [(1, (1, 1)), (2, (2, 3)), (3, (3, 3))]),
            ("ⓕ", joined, (),
             [("body[1]", 0, 2, cache)],
             [(1, (1, 1)), (2, (2, 2)), (2, (2, 2))])):
        got, shown = made(middle, sections)
        if got != want:
            bad.append("증인 머리나눔%s — 경계가 %r 다 (기대 %r). **첫 글자 앞 "
                       "나눔과 그 자리 캐시는 1 ≤ C₀ ≤ L 이고 머리에 선언이 "
                       "없을 때 한 넘김이다**" % (tag, got, want))
        if shown != pages:
            bad.append("증인 머리나눔%s — 블록 쪽이 %r 다 (기대 %r)"
                       % (tag, shown, pages))

    first, middle, last = "앞 문단이다.", "나눔 뒤 문단이다.", "뒤 문단이다."
    body = (_w_para(first) + "<w:p>" + _BREAK
            + "<w:r><w:lastRenderedPageBreak/><w:t>%s</w:t></w:r></w:p>"
            % middle + _w_para(last))
    got = [line for line in _docx_text(body).split("\n") if line.strip()]
    want = ["[Page_1]", first, "[Page_2]", middle, last]
    if got != want:
        bad.append("증인 머리나눔ⓐ — 줄이 %r 다 (기대 %r). **나눔과 캐시가 한 "
                   "넘김이면 범위 표지가 없고 뒤 문단은 같은 쪽이다**"
                   % (got, want))


def witness_turn(bad: list) -> None:
    """합성 증인 — **앞 행의 넘김을 다음 행이 이어 적은 캐시는 같은 넘김이다** (F-144).

    쪽이 표의 한 행 가운데서 넘어가면 이어지는 칸은 그 행 **안**에 캐시를
    적고, 그 쪽에서 끝난 열은 **다음 행 칸의 첫 글자 앞**에 캐시를 적는다. 그래서
    행 r 에 캐시가 있고 행 r+1 의 캐시가 **모두 칸의 첫 글자 앞**이며 행 r 에서
    캐시가 난 열과 **겹치지 않으면** 행 r+1 의 그 캐시는 행 r 의 넘김이다 —
    경계를 더하지 않는다. 열이 겹치면 그 열이 다시 넘어간 것이고, 칸 가운데
    문단의 머리는 그 칸이 쪽에 걸친 것이라 새 넘김이다.

    본문은 2열 2행 표와 그 뒤 글자 문단이다. 행 0 열 0 칸은 `가나` 한 문단이고
    ⓓ 밖에서는 `나` 앞에 캐시가 있다(문단 가운데 — 표는 1쪽에서 시작한다).
    기댓값을 **글자로 적는다** (§6.5) — 경계는 `(블록, 안, 여는 쪽, 원천)` ·
    블록 쪽은 `(쪽, 범위)` 다.

        ⓐ 행 1 열 1 칸의 첫 글자 앞에 캐시      경계 1 — 표 1-2쪽 · 뒤 문단 2쪽
        ⓑ 행 1 열 0 칸의 첫 글자 앞에 캐시      경계 2 — 앞 행과 같은 열 ·
                                              표 1-3쪽 · 뒤 문단 3쪽
        ⓒ 행 1 열 1 칸 둘째 문단의 머리에 캐시   경계 2 — 칸의 첫 글자 앞이
                                              아니다 · 표 1-3쪽 · 뒤 문단 3쪽
        ⓓ 행 0 에 캐시 없음 · 행 1 은 ⓐ 와 같다  경계 1 — 이을 넘김이 없다 ·
                                              표 1-2쪽 · 뒤 문단 2쪽

    ⓐ 가 규칙을, ⓑ 가 열 조건을, ⓒ 가 "문단 머리" 가 아니라 "칸의 첫 글자
    앞" 인 것을, ⓓ 가 앞 행에 캐시가 있어야 하는 것을 가른다.
    """
    def para(text, marks=()):
        return ir0.Paragraph(inlines=(ir0.Run(text=text),), page_marks=marks)

    def made(rows):
        """행 → 칸 → 블록 열 → (경계 열, 블록마다 (쪽, 범위))."""
        table = ir0.Table(rows=tuple(
            ir0.Row(cells=tuple(ir0.Cell(blocks=blocks) for blocks in row))
            for row in rows))
        marks, bounds = _pages.label(ir0.Document(body=(table, para("다"))))
        return ([(b.block, b.inside, b.page, b.sources) for b in bounds],
                [(m.page, m.span) for m in marks])

    middle = (para("가나", marks=(1,)),)          # 문단 가운데
    quiet = (para("가나"),)
    plain = (para("가"),)
    lead = (para("가", marks=(0,)),)              # 칸의 첫 글자 앞
    later = (para("가"), para("나", marks=(0,)))  # 칸 둘째 문단의 머리
    first = ("body[0]", 1, 2, ("page_marks[1]",))
    again = ("body[0]", 2, 3, ("page_marks[0]",))
    for tag, rows, want, pages in (
            ("ⓐ", ((middle, plain), (plain, lead)),
             [first], [(1, (1, 2)), (2, (2, 2))]),
            ("ⓑ", ((middle, plain), (lead, plain)),
             [first, again], [(1, (1, 3)), (3, (3, 3))]),
            ("ⓒ", ((middle, plain), (plain, later)),
             [first, again], [(1, (1, 3)), (3, (3, 3))]),
            ("ⓓ", ((quiet, plain), (plain, lead)),
             [("body[0]", 1, 2, ("page_marks[0]",))],
             [(1, (1, 2)), (2, (2, 2))])):
        got, shown = made(rows)
        if got != want:
            why = ("**앞 행의 넘김을 이어 적은 캐시를 새 넘김으로 세고 있다**"
                   if len(got) > len(want)
                   else "**새 넘김까지 앞 행의 넘김으로 접었다**")
            bad.append("증인 같은넘김%s — 경계가 %r 다 (기대 %r). %s"
                       % (tag, got, want, why))
        if shown != pages:
            bad.append("증인 같은넘김%s — 블록 쪽이 %r 다 (기대 %r)"
                       % (tag, shown, pages))


# 첫 블록 증인의 스타일 — `Divider` 는 `pageBreakBefore` 를 `Base` 에서 물려받는다
_FIRST_STYLES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                 '<w:styles %s><w:style w:type="paragraph" w:styleId="Base">'
                 '<w:name w:val="Base"/><w:pPr><w:pageBreakBefore/></w:pPr>'
                 '</w:style><w:style w:type="paragraph" '
                 'w:styleId="Divider"><w:name w:val="Divider"/>'
                 '<w:basedOn w:val="Base"/></w:style></w:styles>' % _W)


def witness_first(bad: list) -> None:
    """합성 증인 — **문서 첫 블록의 `pageBreakBefore` 는 쪽 경계가 아니다** (F-158).

    첫 블록은 이미 첫 쪽의 머리다 — 앞에 내용이 없으므로 그 블록의
    `pageBreakBefore`(직접 · 스타일 사슬)는 새 쪽을 열지 않는다. Word 도 첫
    문단의 이 속성으로 빈 쪽을 만들지 않는다. 전에는 그 자리를 경계로 세어
    1쪽이 비고 모든 쪽 번호가 하나씩 밀렸다 — 첫 표지가 `[Page_2]` 였다.

    둘째 블록부터의 `pageBreakBefore` 와 첫 블록 머리의 다른 경계는 그대로다 —
    첫 글자 앞이 `w:br type="page"` 이면 Word 는 빈 1쪽을 만든다. 그 뒤의
    캐시는 Word 가 저장한 꼴이고 F-132 가 나눔과 한 넘김으로 접는다.

    합성 `.docx` 를 제품 전체로 돌린다. 기하가 없어 P₁ 은 더하지 않는다.
    기댓값은 출력 전체를 **글자로 적는다** (§6.5).

        ⓐ 첫 문단에 직접 선언 · 문단              [Page_1] · 가 · 나
        ⓑ 첫 문단의 스타일이 사슬로 물려받는다 · 문단
                                                 [Page_1] · 가 · 나
        ⓒ 문단 · 둘째 문단에 직접 선언             [Page_1] · 가 · [Page_2] · 나
        ⓓ 첫 문단이 [나눔][캐시][글자] · 문단       [Page_2] · 가 · 나
        ⓔ ⓓ 의 첫 문단에 직접 선언이 함께          [Page_2] · 가 · 나

    ⓐ 가 규칙을, ⓑ 가 스타일 사슬도 같음을, ⓒ 가 둘째 블록부터는 그대로임을,
    ⓓ 가 첫 블록 머리의 나눔 · 캐시 경계는 그대로임을 지킨다. ⓔ 는 둘이 한
    문단에 겹친 자리다 — 선언을 세면 머리 경계(선언)와 블록 안 경계(나눔)가
    두 넘김이 되어 `[Page_2-3]` 이 나온다.
    """
    lead = ('<w:p>%s' + _BREAK + '<w:r><w:lastRenderedPageBreak/>'
            '<w:t>가</w:t></w:r></w:p>')
    chained = ('<w:p><w:pPr><w:pStyle w:val="Divider"/></w:pPr>'
               '<w:r><w:t>가</w:t></w:r></w:p>')
    for tag, body, want in (
            ("ⓐ", _w_para("가", page=True) + _w_para("나"),
             "[Page_1]\n\n가\n\n나\n"),
            ("ⓑ", chained + _w_para("나"), "[Page_1]\n\n가\n\n나\n"),
            ("ⓒ", _w_para("가") + _w_para("나", page=True),
             "[Page_1]\n\n가\n\n[Page_2]\n\n나\n"),
            ("ⓓ", lead % "" + _w_para("나"), "[Page_2]\n\n가\n\n나\n"),
            ("ⓔ", lead % "<w:pPr><w:pageBreakBefore/></w:pPr>"
             + _w_para("나"), "[Page_2]\n\n가\n\n나\n")):
        got = _docx_text(body, styles=_FIRST_STYLES)
        if got != want:
            bad.append("증인 첫블록%s — 출력이 %r 다 (기대 %r). **문서 첫 "
                       "블록의 `pageBreakBefore` 는 쪽을 열지 않는다 — "
                       "둘째 블록부터와 첫 블록 머리의 나눔 · 캐시는 "
                       "그대로다**" % (tag, got, want))


# 칸 안 나눔 증인의 절 — Q-175 의 시험 문서와 같은 쪽 크기 · 여백이다
_CELL_SECT = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar '
              'w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
              'w:header="708" w:footer="708" w:gutter="0"/></w:sectPr>')


def _w_cells(shape: str, at: dict) -> str:
    """Q-175 가 Word 로 연 시험 문서의 본문 — 같은 짜임으로 짓는다
    (`05_external/tools/q175_word_cells.py` 의 `document_xml`).

    `shape` 는 `1×1` · `2×1` · `1×1 중첩` 이고 `at` 은 자리 → 그 자리에 둘
    나눔 런(`_BREAK`) 수다. 글자는 영문 대문자 하나씩이다.

        body[0]  문단 — A ·[본문]· B ·[본문 끝]
        body[1]  표 (테두리 single · 열 하나 · 칸 폭 4000)
                   행 0 칸  문단 — [칸 머리]· X ·[칸 가운데]· Y ·[칸 첫 문단 끝]
                            문단 — [칸 둘째]· Z ·[칸 끝]
                            중첩 표 (칸 폭 3000 · 칸: 문단 — [중첩 칸 머리]· N)
                            · 빈 문단                          (1×1 중첩만)
                   행 1 칸  문단 — [행 1 머리]· W               (2×1 만)
        body[2]  문단 — C
    """
    def cut(slot):
        return _BREAK * at.get(slot, 0)

    def para(inner):
        return "<w:p>%s</w:p>" % inner

    def run(text):
        return "<w:r><w:t>%s</w:t></w:r>" % text

    def row(paras, width):
        return ('<w:tr><w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>'
                "</w:tcPr>%s</w:tc></w:tr>" % (width, "".join(paras)))

    def table(rows, width):
        line = ('<w:%s w:val="single" w:sz="4" w:space="0" '
                'w:color="000000"/>')
        sides = ("top", "left", "bottom", "right", "insideH", "insideV")
        return ('<w:tbl><w:tblPr><w:tblW w:w="0" w:type="auto"/>'
                "<w:tblBorders>%s</w:tblBorders></w:tblPr><w:tblGrid>"
                '<w:gridCol w:w="%d"/></w:tblGrid>%s</w:tbl>'
                % ("".join(line % side for side in sides), width,
                   "".join(rows)))

    cell = [para(cut("칸 머리") + run("X") + cut("칸 가운데") + run("Y")
                 + cut("칸 첫 문단 끝")),
            para(cut("칸 둘째") + run("Z") + cut("칸 끝"))]
    if shape == "1×1 중첩":
        cell += [table([row([para(cut("중첩 칸 머리") + run("N"))], 3000)],
                       3000), "<w:p/>"]
    rows = [row(cell, 4000)]
    if shape == "2×1":
        rows.append(row([para(cut("행 1 머리") + run("W"))], 4000))
    return (para(run("A") + cut("본문") + run("B") + cut("본문 끝"))
            + table(rows, 4000) + para(run("C")) + _CELL_SECT)


def witness_cell(bad: list) -> None:
    """합성 증인 — **표 칸 안의 `w:br type="page"` 는 쪽 경계가 아니다** (F-160).

    Word 는 표 칸 안 문단의 수동 쪽 나눔을 따르지 않는다 — 칸의 어느 자리든,
    같은 자리에 둘이든, 칸 문단 끝(뒤에 글자가 없다)이든, 중첩 표의 칸이든
    쪽을 넘기지 않는다. 본문 문단의 나눔은 하나씩 따른다 (Q-175 · 합성 시험
    문서). P₀ 는 칸 안 나눔을 본문 나눔과 같이 블록 안 경계 · 머리 접기
    (F-132) · 다음 블록 머리 경계(문단 끝 나눔)로 세어 Word 에 없는 쪽을
    만들었다. **칸 안의 캐시는 그대로 센다** — Word 가 그 자리에서 쪽을
    넘겼다고 적은 관측이다.

    ①~⑧ · ⓐⓑⓒ 는 Q-175 가 Word 로 연 시험 문서와 같은 짜임의 합성 `.docx`
    (`_w_cells`)를 제품 전체로 돌린다. 기댓값은 **Word 가 찍은 쪽 수**를
    글자로 적고(`05_external/results/Q175_word_cells.txt` · §6.5) 출력
    표지가 덮은 마지막 쪽과 견준다. 기준은 짜임만으로 1쪽임을 보인다.

        기준   1×1 · 나눔 없음                          1쪽
        ⓐ     본문 문단 글자 가운데 하나                  2쪽
        ⓑ     본문 문단 같은 자리 둘                      3쪽
        ⓒ     본문 문단 끝 하나 (뒤에 글자 없음)            2쪽
        ①     칸 첫 글자 앞 하나                          1쪽
        ②     칸 글자 가운데 하나                         1쪽
        ③     칸 둘째 문단 머리 하나                      1쪽
        ④     칸 첫 글자 앞 같은 자리 둘                  1쪽
        ⑤     2×1 표 둘째 행 칸 머리 하나                 1쪽
        ⑥     칸 마지막 문단 끝 하나                      1쪽
        ⑦     칸 첫 문단 끝 하나 (같은 칸에 문단이 이어진다) 1쪽
        ⑧     중첩 표 칸 머리 하나                        1쪽

    ⓐⓑⓒ 가 본문 나눔은 그대로임을, ⑥⑦ 이 다음 블록 머리로 가는 길을, ⑧ 이
    중첩 깊이와 무관함을 가른다.

        ㉮  2×1 표 둘째 행 칸 머리 [캐시][나눔][글자] (IR₀ 로 짓는다)
               경계 하나 — body[1] 안 · 2쪽 · 캐시 · 표 1-2쪽 · 뒤 문단 2쪽

    ㉮ 는 F-132 관측(`a93b5d62` body[15])의 꼴이다 — 캐시와 나눔이 한 넘김이고
    그 기록은 캐시다. 표 첫 칸 머리의 같은 꼴(머리 접기 길)은 `witness_lead`
    ⓕ 가 지킨다.
    """
    for tag, shape, at, word in (
            ("기준", "1×1", {}, 1),
            ("ⓐ", "1×1", {"본문": 1}, 2),
            ("ⓑ", "1×1", {"본문": 2}, 3),
            ("ⓒ", "1×1", {"본문 끝": 1}, 2),
            ("①", "1×1", {"칸 머리": 1}, 1),
            ("②", "1×1", {"칸 가운데": 1}, 1),
            ("③", "1×1", {"칸 둘째": 1}, 1),
            ("④", "1×1", {"칸 머리": 2}, 1),
            ("⑤", "2×1", {"행 1 머리": 1}, 1),
            ("⑥", "1×1", {"칸 끝": 1}, 1),
            ("⑦", "1×1", {"칸 첫 문단 끝": 1}, 1),
            ("⑧", "1×1 중첩", {"중첩 칸 머리": 1}, 1)):
        text = _docx_text(_w_cells(shape, at))
        got = max((int(m.group(2) or m.group(1)) for m in PAGE.finditer(text)),
                  default=0)
        if got != word:
            bad.append("증인 칸나눔%s — 출력의 마지막 쪽이 %d 다 (Word %d쪽). "
                       "**표 칸 안의 `w:br page` 는 쪽 경계가 아니고 본문 "
                       "문단의 것은 하나씩 경계다**" % (tag, got, word))

    para = ir0.Paragraph
    table = ir0.Table(rows=(
        ir0.Row(cells=(ir0.Cell(blocks=(
            para(inlines=(ir0.Run(text="X"),)),)),)),
        ir0.Row(cells=(ir0.Cell(blocks=(
            para(inlines=(ir0.Break(kind="page"), ir0.Run(text="W")),
                 page_marks=(0,)),)),))))
    marks, bounds = _pages.label(ir0.Document(body=(
        para(inlines=(ir0.Run(text="A"),)), table,
        para(inlines=(ir0.Run(text="C"),)))))
    got = [(b.block, b.inside, b.page, b.sources) for b in bounds]
    want = [("body[1]", 1, 2, ("page_marks[0]",))]
    if got != want:
        bad.append("증인 칸나눔㉮ — 경계가 %r 다 (기대 %r). **칸 안 캐시는 "
                   "그대로 세고 칸 안 나눔은 세지 않는다**" % (got, want))
    shown = [(m.page, m.span) for m in marks]
    if shown != [(1, (1, 1)), (1, (1, 2)), (2, (2, 2))]:
        bad.append("증인 칸나눔㉮ — 블록 쪽이 %r 다 (기대 %r)"
                   % (shown, [(1, (1, 1)), (1, (1, 2)), (2, (2, 2))]))


def _bundles(nodes) -> dict:
    """블록 경로 → 그 블록이 든 **캡션–표 묶음**의 표 경로 (F-112).

    표 앞에 나가는 캡션은 짝(`target`)이 표이고 배치된 순서에서 그 표보다
    앞이다 — 원래 표 위에 있던 것과 M2′ 가 표 아래에서 옮긴 것이 다 든다.
    그 캡션과 표가 한 묶음이다. **묶음의 구성만 IR₁ 노드(짝 · 배치 순서)에서
    읽는다** — 이 검사가 보는 것은 표지이고, 표지의 값은 `pages1` 에서 센다.
    """
    at = {node.path: index for index, node in enumerate(nodes)}
    tag = {node.path: node.tag for node in nodes}
    out = {}
    for node in nodes:
        if (node.tag == "caption" and tag.get(node.target) == "table"
                and at[node.path] < at[node.target]):
            out[node.path] = node.target
            out[node.target] = node.target
    return out


def marks(case: str, path: str, bad: list, fired: set) -> None:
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

    ③ 의 **알려진 실패**(`KNOWN` 의 쪽)는 표시만 하고 `fired` 에 적는다 —
    기댓값은 그대로이고 목록 밖의 쪽만 어긋남이다.

    ④ 는 두 갈래를 **모두** 센다 — 범위로 내야 하는데 안 낸 블록과, 범위로
    내지 말아야 하는데 낸 블록이다 (§6.6).

    ③④ 의 단위는 블록이고, **캡션–표 묶음**(표 앞에 나가는 캡션과 그 표)만
    한 단위다 (F-112 · `_bundles`). 단위 안에서 쪽을 연 블록이 둘 이상이면
    표지 하나 — 가장 앞 쪽부터 그 블록들의 가장 뒤 끝 쪽까지 — 를 기대하고,
    뒤 블록이 연 쪽은 그 범위가 덮는다. 하나면 블록 하나와 같다.
    """
    doc = parse.parse(path)
    labels = pipeline.run(doc)
    if not labels.pages1:
        return
    text, _ = convert(path)
    unit = _bundles(materialize.apply(labels.refined, labels.tables,
                                      walk.tables(doc),
                                      pages=labels.pages1).nodes)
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
    opened: dict = {}               # 단위 → 쪽을 연 라벨 (문서 순서)
    for label in labels.pages1:
        if label.page > previous:
            opened.setdefault(unit.get(label.path, label.path),
                              []).append(label)
        previous = max(previous, label.page)
    for members in opened.values():
        first = min(label.span[0] for label in members)
        last = max(label.span[1] for label in members)
        want.append(first)
        if last > first:
            ranges.append("[Page_%d-%d]" % (first, last))
    shown = [m.group(0) for m in seen if m.group(2)]
    lost = [x for x in ranges if x not in shown]
    if lost:
        bad.append("%s — **걸친 블록인데 범위 표지가 없다 %s** (출력 %s)"
                   % (case, lost[:6], shown[:6]))
    over = [x for x in shown if x not in ranges]
    if over:
        bad.append("%s — 걸치지 않았는데 범위 표지가 있다 %s"
                   % (case, over[:6]))
    missing = []
    for n in want:
        if n in set(got):
            continue
        code = known_as(case, n)
        if not code:
            missing.append(n)
            continue
        fired.add((case, n))
        print("%-28s KNOWN %s — 표지가 없는 쪽 %d" % ("", code, n))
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
    witness_tail(bad)
    witness_tall(bad)
    witness_kind(bad)
    witness_blank(bad)
    witness_renumber(bad)
    witness_decl(bad)
    witness_glyph(bad)
    witness_floor(bad)
    witness_columns(bad)
    witness_atleast(bad)
    witness_before(bad)
    witness_merge(bad)
    witness_lists(bad)
    witness_bundle(bad)
    witness_sdt(bad)
    witness_lead(bad)
    witness_turn(bad)
    witness_first(bad)
    witness_cell(bad)
    # 탐침·증인과 문서의 어긋남을 **한 수로 세지 않는다** — 분모가 다르다
    synthetic = len(bad)
    fired: set = set()
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        check(case, path, bad)
        marks(case, path, bad, fired)
    stale = stale_known(fired)
    for one in stale:
        bad.append("낡은 KNOWN — 발화하지 않았다: %s %d쪽 %s" % one)
    print()
    if not bad:
        print("문서 %d개 · **목록 밖** 어긋남 0건 · KNOWN 발화 %d건"
              % (len(found), len(fired)))
        return 0
    print("── 어긋남 ──")
    for line in bad:
        print("   %s" % line)
    print()
    print("어긋남 %d건 — 탐침·증인 %d건 · 문서 쪽 %d건 · 낡은 KNOWN %d건 "
          "(문서 %d개) · KNOWN 발화 %d건"
          % (len(bad), synthetic, len(bad) - synthetic - len(stale),
             len(stale), len(found), len(fired)))
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
