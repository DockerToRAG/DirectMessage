# -*- coding: utf-8 -*-
"""Q-149 — 쪽 수가 틀리는 원인 넷의 규모와 고칠 안 A · B · C 의 양방향 효과. 측정 전용.

    python3 -I -B 05_external/tools/q149_causes.py --src <사본의 03_src> \\
        -l <경로 목록 파일> [--lo <LibreOffice 쪽 수 표>] [--word <Word 실측 표>] \\
        [--tsv <문서별 표를 쓸 자리>] > 05_external/results/Q149_report.txt

제품 · 검사기를 바꾸지 않는다. 고칠 안은 **이 도구 안의 메모리 수정**이다 — IR₀ 의
사본에서 캐시 자리를 빼거나, 제품 `pages._signals` 를 잠깐 바꿔 끼우거나, 추정
경계를 이 도구가 따로 더한다. 결과는 표준출력에 쓰고 끝값은 0 이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 경로 · 행 · 칸 번호 · 쪽 수 · 높이 · 경계의 원천 조각 ·
스타일의 글꼴 이름과 크기 · `AppVersion` 뿐이다. 문서 이름은
`q140_jumps.short` 를 따른다.

## 사본을 읽는다 — 스스로 멈춘다

`q140_jumps.py` 를 불러 쓴다(고치지 않는다). 그 모듈이 `--src` 가 저장소 밖의
사본인지 · 묶음 해시가 맞는지 · `word2md` 가 사본에서 왔는지 확인한다. 묶음
해시는 **이 도구에 글자로 적은 기준**(`BASE_TREE`)과 견준다 — 다르면 멈춘다.
변환이 실패한 문서가 있거나 아래 자체 점검이 하나라도 어긋나도 멈춘다.

## 기준 셋

    Pages       원문 `docProps/app.xml` 의 `Pages` (`q140_jumps.app_pages` — 제품을
                쓰지 않는다). 낡은 값이 섞여 있다
    LibreOffice `--lo` 표의 `libreoffice` 열 (사용자가 따로 조판한 값)
    Word 실측   `--word` 표의 여섯째 열 (감독이 이 맥의 Word 로 열어 읽은 값 ·
                정수가 아닌 줄은 뺀다). 그 표의 줄이 어떤 문서인지는 머리에 적는다

우리 쪽 수는 출력 표지(`[Page_n]` · `[Page_a-b]`)가 보인 가장 큰 쪽이다. 고칠
안을 넣은 쪽 수도 바꾼 쪽 라벨로 **M · E 를 다시 돌린 출력**에서 읽는다.

양방향(AGENTS §6.6) — 고칠 안마다 기준과의 거리가 줄어든 문서 · 쪽 수가 그대로인
문서 · 쪽 수는 바뀌었는데 거리가 같은 문서 · 거리가 늘어난 문서를 같은 줄에
적는다.

## 낱말

    캐시        `Paragraph.page_marks` 의 자리 하나 (`w:lastRenderedPageBreak`)
    경계        제품의 `Boundary`. 원천은 `sources` 의 조각으로만 가른다 (D-88)
    단위        추정기가 높이를 쌓는 낱개 — 최상위 블록. **안에 캐시 경계가 있는
                최상위 표만 행으로 가른다** (C 의 갈래들에서만)
    틈          이웃한 두 P₀ 경계(문서 처음 · 끝 포함) 사이의 단위들. 안에 P₀
                경계가 있는 단위는 틈의 끝이고 어느 틈에도 들지 않는다 — 그
                단위에서 경계 앞뒤로 높이가 어떻게 갈리는지 모른다
    틈의 높이   단위 높이 ÷ 그 단위의 쪽 높이의 합 (쪽 단위 · 분수로 센다)

## A — F-144 · 표에서 한 넘김이 두 행에 기록된다

표 안 캐시를 제품과 같은 단위(가장 안쪽 표의 행 · 칸 · 칸 안 순서)로 전사한다.
칸의 열은 `grid.spans` 의 격자 열 범위다. **문단 머리**는 그 문단에서 캐시 앞에
글자가 없다는 뜻이고 **칸의 첫 글자 앞**은 그 칸에서 캐시 앞에 글자가 없다는
뜻이다(뒤의 것이 더 좁다).

    자리 (A)    같은 표의 이웃한 두 행 r−1 · r 에 모두 캐시가 있고, 행 r 의 캐시가
                **모두 문단 머리**이며, 행 r 의 캐시가 난 칸들의 열이 행 r−1 의
                캐시가 난 칸들의 열과 겹치지 않는다 — 카드의 글자 그대로
    A′          A 의 자리 가운데 행 r 의 캐시가 **모두 칸의 첫 글자 앞**인 것 —
                F-144 가 적은 꼴("다음 행 첫 문단 머리")로 좁힌 곁 변형
    A″          행 r 의 캐시가 모두 칸의 첫 글자 앞이고, 그 열이 행 r−1 의
                **마지막 넘김**(칸 안 순서가 가장 큰 캐시들)을 적은 칸들의 열과
                겹치지 않는다 — 열을 견주는 대상을 넓힌 곁 변형 (A′ 를 품는다)
    고칠 안     자리마다 행 r 의 **칸 안 순서 0** 캐시를 IR₀ 사본에서 뺀다 — 그
                묶음을 앞 행의 넘김과 하나로 본 것과 같다(제품의 (행, 순서)
                묶음에서 행 r 의 넘김이 하나 준다). 자리는 고치기 전 캐시로
                판정한다 — 앞 행이 이미 자리여도 다음 행을 다시 본다(이어진 자리)

## B — F-145 · 다단 구역에서는 단마다 캐시가 남는다

    다단 구역   `Section.columns ≥ 2` 인 절. 블록의 절은 `heights.frames` 와 같은
                길로 정한다
    고칠 안 B   다단 구역 안에서 **캐시만 실린 경계**를 문서 순서로 1, 2, … 로
                세어 단 수 n 의 배수 번째만 쪽 넘김으로 남기고 나머지(단 넘김)는
                뺀다. 세는 수는 구역이 바뀌거나 **선언 경계**(절 · 쪽 나눔 ·
                `pageBreakBefore` — 캐시가 함께 실려도 선언이다)를 만나면 0 으로
                돌아간다 — 그 자리는 첫 단에서 다시 시작한다. 뺀 캐시는 경계가
                아니다 — 꼬리(D-156)는 남은 마지막 캐시 뒤에서 시작한다.
                단 나눔 선언(`w:br type="column"`)은 세기만 하고 쓰지 않는다

## C — F-146 · 틈 추정

제품의 꼬리 추정(`pages.refine` 의 채우기)을 **문서 처음부터** 돌린다. 규칙은
제품과 같다 — 머리 경계에서 누적 0 · 넘치는 단위는 다음 쪽으로 민다(추정 머리
경계) · 한 단위가 쪽 높이를 넘으면 넘는 자리마다 단위 안 경계. 덧붙인 것은 둘:

    ㉮ 안에 **캐시 경계**가 있는 단위는 밀지 않고 높이를 쌓지 않으며 그 뒤 누적을
       0 으로 둔다 — 캐시가 그 단위 안의 넘김 자리이고 앞뒤 높이는 모른다
       (`_tail_start` 가 "블록 안 캐시면 다음 블록부터" 로 읽는 것과 같은 결)
    ㉯ 안에 캐시 경계가 있는 최상위 표는 **행을 단위로** 가른다. 행 높이는 제품
       `heights.table_height` 를 한 행짜리 표에 부른 값이다. 캐시 묶음의 캐시가
       모두 그 최상위 칸의 첫 글자 앞이면 그 경계는 **행 머리**이고 아니면 행 안이다

안에 선언 경계만 있는 단위는 제품 그대로다(밀고 · 쌓고 · 단위 안 경계는 더하지
않는다). 캐시가 없는 문서는 제품과 같은 결과가 나온다.

    구역 (가)   마지막 캐시 경계 앞의 틈
         (나)   마지막 캐시 경계 뒤이지만 제품의 꼬리가 시작하기 전 — 같은 표 안의
                남은 행
         (다)   제품의 꼬리 (D-156 — 제품이 이미 추정한다)
    표 안 / 밖  더한 경계가 표의 행 머리 · 행 안 · 통째 표의 안이면 표 안, 그 밖
                (문단 · `Sdt` · 표 블록의 머리)은 표 밖
    C 문턱 t    곁 변형(`fill_margin`) — 구역 (가) · (나) 의 틈에서 누적 높이가
                t, t+1, … 쪽을 넘을 때마다 경계 하나(높이 h 인 틈에 ⌈h − t⌉ 개).
                단위를 밀어 남는 높이는 세지 않고, 꼬리는 제품 그대로다. t 는
                **민감도를 보려는 값**이지 제품에 넣자는 상수가 아니다

## 고칠 안의 묶음

카드의 안은 `A` · `B` · `C` · `A+B+C` 다. `A′` · `A″` · `C 문턱 t` 와 그 묶음은
카드의 안이 증거 문서에서 어긋난 자리를 보려고 둔 곁 변형이다. 묶음은 A(캐시
빼기) → B(신호 거르기) → P₀ → C(추정 경계) 차례로 넣는다.

## 자체 점검 (머리에 수를 적는다 — 하나라도 어긋나면 멈춘다)

    ① `walk` 의 (문단, 행 자리, 칸 자리) 열 = 제품 `pages._paragraphs`
    ② 자리를 붙인 신호 복제 = 제품 `pages._signals` (고치기 전 · A 를 넣은 사본)
    ③ 복제 신호로 낸 P₀ = 제품 `bounds0`, 이 도구의 채우기를 꼬리에서만 · 행으로
       가르지 않고 돌린 (쪽 라벨, 경계) = 제품 `pages1` · `bounds1`
    ④ 행 높이의 합 = 제품의 표 높이, 단위 높이의 합 = 제품 `heights`
    ⑤ 고치기 전 사슬의 출력 = 제품 `convert`, 출력의 가장 큰 쪽 = `verdict.pages`
    ⑥ `q140_jumps` 의 증인 셋
    ⑦ 캐시가 없는 문서에서 C 의 (쪽 라벨, 경계) = 제품

## D · E — 문서 하나씩

`D_DOC` 은 틈을 모두 적는다 — 틈마다 단위의 종류 · 인라인 그림 높이 · 떠 있는
그림 · 글상자에서 펼친 블록과 C 가 더한 경계의 자리. `E_DOC` 은 블록 종류별 추정
높이 · 줄 수 · 추정기가 쓴 글자 크기의 출처 · 간격 선언을 적고, 원문
`styles.xml` 을 독립으로 읽어 기본 문단 스타일의 `sz` · 글꼴을 견준다. 설명용
변형(메모리)의 글꼴 상수는 그 자리에 글자로 적는다. 같은 꼴의 규모(기본 문단
스타일의 `sz` 를 읽지 않는 문단)는 목록 전체에서 센다.
"""

from __future__ import annotations

import collections
import dataclasses
import fractions
import hashlib
import importlib.util
import math
import os
import sys
import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, List, Optional, Tuple

# 카드가 정한 기준 제품 — `git rev-parse a6a8e91:03_src`
BASE_TREE = "70b138f7f5dd7cdeea780e856dbcc13dd707d0cb"
USAGE = ("사용법: q149_causes.py --src <사본의 03_src> [-l <경로 목록 파일>]... "
         "[--lo <표>] [--word <표>] [--tsv <자리>] [<.docx 경로>]...")

# 증거 문서 (카드) — 이름은 `q140_jumps.short` 꼴
A_DOCS = ("88db1921ee70ffb9", "a9dbf0ebd813e064")
B_DOCS = ("7eddd8e4884fe195",)
C_DOCS = ("eb1eea3a774fdeaf", "5d23778106a93364")
D_DOC = "3256166d0e927547"
E_DOC = "8152a6be0e2692d4"


def _take(argv):
    """인자를 import 보다 먼저 꺼낸다 — ({옵션: 값}, 경로 열)."""
    opts = {"--src": None, "--lo": None, "--word": None, "--tsv": None}
    lists, paths = [], []
    index = 1
    while index < len(argv):
        one = argv[index]
        if (one in opts or one == "-l") and index + 1 < len(argv):
            if one == "-l":
                lists.append(argv[index + 1])
            else:
                opts[one] = argv[index + 1]
            index += 2
            continue
        paths.append(one)
        index += 1
    if not opts["--src"]:
        raise SystemExit(USAGE)
    for name in lists:
        with open(name, encoding="utf-8") as handle:
            paths.extend(line.rstrip("\n") for line in handle if line.strip())
    return opts, paths


def _load_q140(src: str):
    """`q140_jumps` 를 불러온다 — 그 모듈이 사본을 확인하고 `word2md` 를 올린다."""
    here = os.path.dirname(os.path.realpath(__file__))
    spec = importlib.util.spec_from_file_location(
        "q140_jumps", os.path.join(here, "q140_jumps.py"))
    module = importlib.util.module_from_spec(spec)
    saved = sys.argv
    sys.argv = [saved[0], "--src", src, "--tree", BASE_TREE]
    try:
        spec.loader.exec_module(module)
    finally:
        sys.argv = saved
    if module.TREE != BASE_TREE:
        raise SystemExit("사본의 묶음 해시 %s 가 기준 %s 와 다르다"
                         % (module.TREE, BASE_TREE))
    return module


OPTS, PATHS = _take(sys.argv)
Q = _load_q140(OPTS["--src"])

from word2md import emit, grid, ir0, materialize, parse      # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import heights, pages, stats                # noqa: E402
from word2md.dla import walk as dla_walk                     # noqa: E402

# 고칠 안 — 이름 → (A 의 갈래, B 를 넣는가, C 의 갈래). C 의 갈래는 `C`(제품의
# 채우기를 문서 처음부터) 또는 문턱(쪽 · `fill_margin`)이다. 카드의 안은
# A · B · C · A+B+C 이고 나머지는 곁 변형이다 (머리말)
VARIANTS = collections.OrderedDict((
    ("A", ("A", False, None)),
    ("A′", ("A′", False, None)),
    ("A″", ("A″", False, None)),
    ("B", ("", True, None)),
    ("C", ("", False, "C")),
    ("C 문턱 1", ("", False, fractions.Fraction(1))),
    ("C 문턱 1.25", ("", False, fractions.Fraction(5, 4))),
    ("C 문턱 1.5", ("", False, fractions.Fraction(3, 2))),
    ("A+B+C", ("A", True, "C")),
    ("A″+C 문턱 1.25", ("A″", False, fractions.Fraction(5, 4))),
    ("A″+C 문턱 1.5", ("A″", False, fractions.Fraction(3, 2))),
))
REFS = ("Pages", "LibreOffice", "Word 실측")


class Mismatch(Exception):
    """자체 점검이 어긋났다."""


# ── IR₀ 걷기 ─────────────────────────────────────────────────────────────


def walk(block, row=None, cell=None, seq=None, where=None):
    """`pages._paragraphs` 와 같은 차례 · 같은 자리 글자에 가장 안쪽 (표, 행, 칸)
    을 붙인다. 표 밖이면 `where` 가 `None` 이다."""
    if seq is None:
        seq = [0]
    if isinstance(block, ir0.Paragraph):
        yield block, row, cell, where
        for item in block.inlines:
            if isinstance(item, ir0.Sdt):
                for inner in item.blocks:
                    yield from walk(inner, row, cell, seq, where)
    elif isinstance(block, ir0.Table):
        seq[0] += 1
        here = "%s/t%d" % (cell or "", seq[0])
        for r, row_node in enumerate(block.rows):
            at_row = "%s/r%d" % (here, r)
            for c, cell_node in enumerate(row_node.cells):
                at_cell = "%s/c%d" % (at_row, c)
                for inner in cell_node.blocks:
                    yield from walk(inner, at_row, at_cell, seq,
                                    (block, r, c))
    elif isinstance(block, ir0.Sdt):
        for inner in block.blocks:
            yield from walk(inner, row, cell, seq, where)


def strip(block, drop):
    """`drop`(문단 id → 뺄 캐시의 차례들)을 뺀 블록 사본."""
    if isinstance(block, ir0.Paragraph):
        inlines = tuple(
            dataclasses.replace(item, blocks=tuple(strip(inner, drop)
                                                   for inner in item.blocks))
            if isinstance(item, ir0.Sdt) else item for item in block.inlines)
        gone = drop.get(id(block), ())
        return dataclasses.replace(
            block, inlines=inlines,
            page_marks=tuple(off for k, off in enumerate(block.page_marks)
                             if k not in gone))
    if isinstance(block, ir0.Table):
        return dataclasses.replace(block, rows=tuple(
            dataclasses.replace(row, cells=tuple(
                dataclasses.replace(cell, blocks=tuple(
                    strip(inner, drop) for inner in cell.blocks))
                for cell in row.cells)) for row in block.rows))
    if isinstance(block, ir0.Sdt):
        return dataclasses.replace(block, blocks=tuple(
            strip(inner, drop) for inner in block.blocks))
    return block


# ── P₀ 신호의 복제 — 자리를 붙인다 ───────────────────────────────────────


@dataclasses.dataclass
class Entry:
    """P₀ 신호 하나 — 제품 `_signals` 의 (원천, 조각)에 자리를 붙인 것."""

    source: str                   # schema | cached
    evidence: str
    row: Optional[int] = None     # 최상위 표 블록이면 그 표의 행
    first: bool = False           # 캐시 — 묶음의 캐시가 모두 칸의 첫 글자 앞


def signals(doc):
    """제품 `pages._signals` 와 같은 (머리, 안쪽) 신호에 자리를 붙인다.

    줄마다 제품과 같은 차례로 적는다 — 자체 점검 ② 가 자리를 뗀 값이 제품과
    같은지 문서마다 본다. 덧붙인 것은 `row`(최상위 표의 행)와 `first` 뿐이다.
    표 블록의 `first` 는 그 **최상위 칸**에서 캐시 앞에 글자가 없다는 뜻이고,
    같은 (행, 순서) 묶음의 캐시가 하나라도 글자 뒤면 거짓이다. 표가 아닌
    블록은 블록 머리 신호인가와 같다.
    """
    size = len(doc.body)
    head: Dict[int, List[Entry]] = {i: [] for i in range(size)}
    body: Dict[int, List[Entry]] = {i: [] for i in range(size)}
    for section, following in zip(doc.sections, doc.sections[1:]):
        if section.at < 0 or following.kind in pages.NO_BREAK:
            continue
        nxt = section.at + 1
        if nxt < size:
            head[nxt].append(Entry("schema", "sectPr@%d→%d %s" % (
                section.at, following.at, following.kind)))
    for index, block in enumerate(doc.body):
        if pages._break_before(block):
            head[index].append(Entry("schema", "pageBreakBefore"))
        top = isinstance(block, ir0.Table)
        seen_text = False
        counted: Dict[tuple, Entry] = {}
        nth: Dict[str, int] = {}
        texted = set()            # 글자가 이미 나온 최상위 칸
        for para, at_row, at_cell, _ in walk(block):
            row = int(at_row.split("/")[2][1:]) if top else None
            lane = "/".join(at_cell.split("/")[:4]) if top else None
            places = []
            for off in para.page_marks:
                mid = bool(para.text[:off].strip())
                before = seen_text or mid
                first = (not mid and lane not in texted) if top else not before
                if at_row is not None:
                    order = nth.get(at_cell, 0)
                    nth[at_cell] = order + 1
                    if (at_row, order) in counted:
                        counted[(at_row, order)].first &= first
                        continue
                    entry = Entry("cached", "", row, first)
                    counted[(at_row, order)] = entry
                else:
                    entry = Entry("cached", "", row, first)
                places.append((before, off, entry))
            count, trailing = pages._page_break_in(para)
            opens = trailing and index + 1 < size
            lead = min(pages._lead(para), count - (1 if opens else 0))
            heads = sum(1 for before, _, _ in places if not before)
            fold = (1 <= heads <= lead
                    and not any(e.source == "schema" for e in head[index]))
            for k in range(count):
                if k == count - 1 and opens:
                    head[index + 1].append(Entry("schema", 'br type="page"'))
                elif k == 0 and fold:
                    head[index].append(Entry("schema", 'br type="page"'))
                else:
                    body[index].append(Entry("schema", 'br type="page"', row))
            for before, off, entry in places:
                if before:
                    entry.evidence = "%s[%d]" % (pages.CACHE_EVIDENCE, off)
                    body[index].append(entry)
                else:
                    entry.evidence = "%s[0]" % pages.CACHE_EVIDENCE
                    head[index].append(entry)
            if para.text.strip():
                seen_text = True
                if top:
                    texted.add(lane)
    for index in range(size):
        if not any(e.source == "schema" for e in head[index]):
            continue
        later = index
        while later < size and pages._runless(doc.body[later]):
            later += 1
        if (index < later < size and head[later]
                and all(e.source == "cached" for e in head[later])):
            head[index].extend(head[later])
            head[later] = []
    return head, body


def plain(signal):
    """자리를 뗀 신호 — 제품 `_signals` 의 꼴."""
    return {index: [(e.source, e.evidence) for e in found]
            for index, found in signal.items()}


def label_from(doc, head, body):
    """신호에서 P₀ — 제품 `pages.label` 에 신호만 바꿔 끼운다. 경계 열을 준다."""
    saved = pages._signals
    pages._signals = lambda _doc: (plain(head), plain(body))
    try:
        return pages.label(doc)[1]
    finally:
        pages._signals = saved


# ── A — 표 안 캐시의 전사와 자리 ──────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Mark:
    """표 안 캐시 하나 — (행, 칸, 칸 안 순서, 문단 머리인가)."""

    para: int                 # id(문단)
    nth: int                  # 그 문단의 `page_marks` 안 차례
    cols: Tuple[int, int]     # 칸이 덮는 격자 열 [시작, 끝)
    order: int                # 칸 안 순서
    head: bool                # 문단 머리 — 그 문단에서 캐시 앞에 글자가 없다
    lead: bool                # 칸의 첫 글자 앞


def table_marks(block):
    """블록 안 표들의 캐시 — (표 자리, 행) → `Mark` 열. 문서 순서다."""
    out = collections.OrderedDict()
    nth: Dict[str, int] = {}
    texted = set()
    spans = {}
    for para, at_row, at_cell, where in walk(block):
        if where is None:
            continue
        table, r, c = where
        if id(table) not in spans:
            spans[id(table)] = grid.spans(table)
        start, end, _ = spans[id(table)][r][c]
        here = at_row.rsplit("/", 1)[0]
        for k, off in enumerate(para.page_marks):
            order = nth.get(at_cell, 0)
            nth[at_cell] = order + 1
            head = not para.text[:off].strip()
            out.setdefault((here, r), []).append(Mark(
                id(para), k, (start, end), order, head,
                head and at_cell not in texted))
        if para.text.strip():
            texted.add(at_cell)
    return out


def _cols(marks) -> frozenset:
    return frozenset(col for mark in marks
                     for col in range(mark.cols[0], mark.cols[1]))


def pairs(marks):
    """이웃한 두 행에 캐시가 있는 자리마다 (표 자리, 행, 갈래, 곁 정보).

    갈래는 `자리`(카드의 조건 둘을 모두 만족) · `열 겹침`(모두 문단 머리인데
    열이 겹친다) · `문단 가운데`(열은 갈리는데 문단 가운데 캐시가 있다) ·
    `둘 다 아님` 이다.
    """
    out = []
    spots = set()
    for (here, r), below in marks.items():
        above = marks.get((here, r - 1))
        if not above:
            continue
        heads = all(mark.head for mark in below)
        apart = not (_cols(below) & _cols(above))
        kind = ("자리" if heads and apart else "열 겹침" if heads
                else "문단 가운데" if apart else "둘 다 아님")
        if kind == "자리":
            spots.add((here, r))
        final = max(mark.order for mark in above)
        out.append(dict(
            table=here, row=r, kind=kind,
            lead=all(mark.lead for mark in below),
            apart_last=not (_cols(below) & _cols(
                [mark for mark in above if mark.order == final])),
            above_mid=any(not mark.head for mark in above),
            chain=(here, r - 1) in spots,
            deep=sum(1 for mark in below if mark.order),
            above_cols=sorted(_cols(above)), below_cols=sorted(_cols(below)),
            above_turns=1 + max(mark.order for mark in above),
            below_turns=1 + max(mark.order for mark in below)))
    return out


# 고칠 안 A 의 갈래 — 이름 → 이웃한 두 행의 기록이 그 안의 자리인가
A_RULES = collections.OrderedDict((
    ("A", lambda item: item["kind"] == "자리"),
    ("A′", lambda item: item["kind"] == "자리" and item["lead"]),
    ("A″", lambda item: item["lead"] and item["apart_last"]),
))


def a_study(doc):
    """(이웃한 두 행의 기록 열, 고칠 안마다 뺄 캐시, 표 안 캐시의 셈)."""
    found = []
    drops: Dict[str, Dict[int, set]] = {name: {} for name in A_RULES}
    count = collections.Counter()
    for index, block in enumerate(doc.body):
        marks = table_marks(block)
        if not marks:
            continue
        count["표"] += len({here for here, _ in marks})
        count["중첩 표"] += len({here for here, _ in marks
                              if here.count("/t") > 1})
        count["행"] += len(marks)
        count["캐시"] += sum(len(v) for v in marks.values())
        for item in pairs(marks):
            item["block"] = index
            found.append(item)
            for name, rule in A_RULES.items():
                if not rule(item):
                    continue
                for mark in marks[(item["table"], item["row"])]:
                    if mark.order == 0:
                        drops[name].setdefault(mark.para, set()).add(mark.nth)
    return found, drops, count


def a_apply(doc, drop):
    """고칠 안 A 를 넣은 IR₀ 사본 — 자리의 순서 0 캐시를 뺀다."""
    if not drop:
        return doc
    return dataclasses.replace(doc, body=tuple(strip(block, drop)
                                               for block in doc.body))


# ── B — 다단 구역 ────────────────────────────────────────────────────────


def sections_of(doc) -> List[Optional[int]]:
    """block 번호 → 그 block 의 절(`doc.sections` 안 차례). `heights.frames` 와
    같은 길이다 — 절은 `at` 에서 끝나고 본문 끝 절이 나머지를 맡는다."""
    ordered = [(k, s) for k, s in enumerate(doc.sections) if s.at >= 0]
    tail = next((k for k, s in enumerate(doc.sections) if s.at < 0), None)
    return [next((k for k, s in ordered if index <= s.at), tail)
            for index in range(len(doc.body))]


def _column_break(para) -> Tuple[int, bool]:
    """(문단 안 `w:br column` 수, 마지막 것 뒤에 글자가 없는가) —
    `pages._page_break_in` 과 같은 꼴이다."""
    count = 0
    trailing = False
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "column":
            count += 1
            trailing = True
        elif ir0.text_of(item).strip():
            trailing = False
    return count, trailing


def _marked(block) -> bool:
    """문단의 글자 자리 0 에 캐시가 있는가."""
    return isinstance(block, ir0.Paragraph) and 0 in block.page_marks


def b_apply(doc, head, body, box, trace=None):
    """고칠 안 B — 다단 구역의 캐시만 실린 신호를 단 수로 나눠 남긴다.

    `head` · `body` 를 **그 자리에서** 고치고 셈을 돌려준다. 머리 신호는 여럿이
    어도 경계 하나다 — 한 번 센다. `trace` 를 주면 캐시 경계마다 (블록, 머리인가,
    세는 수, 단 수, 남겼는가)를 적는다.

    단 나눔 선언은 고칠 안에 쓰지 않고 세기만 한다 — 그 선언이 든 최상위 문단
    가운데 **캐시가 따른 것**은 그 문단의 글자 자리 0 에, 또는 나눔 뒤에 글자가
    없으면 바로 다음 문단의 글자 자리 0 에 캐시가 있는 문단이다.
    """
    sect = sections_of(doc)
    count = collections.Counter()
    seen = set()
    run = 0
    previous = object()
    for index in range(len(doc.body)):
        if sect[index] != previous:
            run = 0
            previous = sect[index]
        frame = box.get(index)
        columns = frame.columns if frame is not None else 1
        if columns < 2:
            continue
        if sect[index] not in seen:
            seen.add(sect[index])
            count["단 %d" % columns] += 1
        count["블록"] += 1
        if isinstance(doc.body[index], ir0.Paragraph):
            breaks, trailing = _column_break(doc.body[index])
            count["단 나눔 선언"] += breaks
            count["단 나눔 문단"] += bool(breaks)
            count["캐시가 따른 단 나눔 문단"] += bool(breaks) and (
                _marked(doc.body[index]) or (
                    trailing and index + 1 < len(doc.body)
                    and _marked(doc.body[index + 1])))
        if head[index]:
            if any(e.source == "schema" for e in head[index]):
                run = 0
                count["선언 머리"] += 1
                count["선언 머리에 실린 캐시"] += any(
                    e.source == "cached" for e in head[index])
            else:
                run += 1
                count["캐시 머리"] += 1
                if trace is not None:
                    trace.append((index, True, run, columns,
                                  not run % columns))
                if run % columns:
                    head[index] = []
                    count["뺀 머리"] += 1
        kept = []
        for entry in body[index]:
            if entry.source == "schema":
                run = 0
                count["선언 안"] += 1
                kept.append(entry)
                continue
            run += 1
            count["캐시 안"] += 1
            if trace is not None:
                trace.append((index, False, run, columns, not run % columns))
            if run % columns:
                count["뺀 안"] += 1
            else:
                kept.append(entry)
        body[index] = kept
    count["구역"] = len(seen)
    return count


# ── C — 단위 · 채우기 · 틈 ────────────────────────────────────────────────


@dataclasses.dataclass
class Unit:
    """추정기가 높이를 쌓는 낱개 — 최상위 블록 또는 가른 표의 행."""

    block: int
    row: Optional[int]        # 가른 표의 행 (가르지 않았으면 None)
    height: int
    limit: int                # 그 블록이 속한 절의 쪽 높이
    table: bool               # 표(또는 표의 행)인가
    head: bool = False        # P₀ 경계가 이 단위 머리에 있다
    cached_head: bool = False  # 그 머리 경계에 캐시가 실렸다
    cache: int = 0            # 단위 안 캐시 경계 수
    decl: int = 0             # 단위 안 선언 경계 수


def row_heights(table, frame, scale, decl) -> List[int]:
    """행마다의 높이 — 제품 `table_height` 를 한 행짜리 표에 부른다."""
    return [heights.table_height(dataclasses.replace(table, rows=(row,)),
                                 frame, scale, decl) for row in table.rows]


def units_of(doc, head, body, tall, box, scale, decl, rows: bool):
    """단위 열. `rows` 가 참이면 안에 캐시 경계가 있는 최상위 표를 행으로 가른다.

    가른 표의 행 높이는 단 수로 나눈 누적의 차다 — 합이 제품 `heights` 의 그
    블록 높이와 같다 (자체 점검 ④).
    """
    out: List[Unit] = []
    for index, block in enumerate(doc.body):
        frame = box.get(index, heights.Frame(height=1, width=1))
        is_table = isinstance(block, ir0.Table)
        opened = bool(head[index])
        cached = any(e.source == "cached" for e in head[index])
        inner_cache = sum(1 for e in body[index] if e.source == "cached")
        inner_decl = len(body[index]) - inner_cache
        if not (rows and is_table and inner_cache):
            out.append(Unit(index, None, tall[index], frame.height, is_table,
                            opened, cached, inner_cache, inner_decl))
            continue
        raw = row_heights(block, frame, scale, decl)
        if sum(raw) != heights.table_height(block, frame, scale, decl):
            raise Mismatch("④ 행 높이의 합 body[%d]" % index)
        first = len(out)
        total = done = 0
        for r, high in enumerate(raw):
            total += high
            upto = -(-total // frame.columns)
            out.append(Unit(index, r, upto - done, frame.height, True))
            done = upto
        if done != tall[index]:
            raise Mismatch("④ 단위 높이의 합 body[%d]" % index)
        out[first].head = opened
        out[first].cached_head = cached
        for entry in body[index]:
            unit = out[first + entry.row]
            if entry.source != "cached":
                unit.decl += 1
            elif entry.first:
                unit.head = unit.cached_head = True
            else:
                unit.cache += 1
    return out


def fill(units, start: int):
    """추정 경계 — (단위 차례, 머리인가, 원천 조각) 열. 제품 `refine` 의 채우기.

    제품과 다른 줄은 `unit.cache` 를 보는 둘뿐이다 (머리말 C ㉮). 꼬리에는
    안에 캐시가 있는 단위가 없으므로 꼬리에서만 돌리면 제품과 같다.
    """
    extra = []
    filled = 0
    for at in range(start, len(units)):
        unit = units[at]
        if unit.head:
            filled = 0
        elif (not unit.cache and filled
              and filled + unit.height > unit.limit):
            extra.append((at, True, "height %d+%d>%d" % (
                filled, unit.height, unit.limit)))
            filled = 0
        if unit.cache:
            filled = 0
            continue
        filled += unit.height
        while filled > unit.limit:
            if not unit.decl:
                extra.append((at, False, "height %d>%d" % (filled,
                                                           unit.limit)))
            filled -= unit.limit
    return extra


def fill_margin(units, tail_at: int, margin):
    """문턱을 둔 틈 추정 — (단위 차례, 머리인가, 원천 조각) 열.

    제품의 꼬리 앞(구역 가 · 나)에서 틈의 누적 높이(쪽)가 `margin`,
    `margin + 1`, … 을 넘을 때마다 경계 하나를 둔다 — 높이가 h 인 틈에
    ⌈h − margin⌉ 개다. 넘은 단위의 머리에 두고, 그 단위가 틈의 첫 단위이거나
    같은 단위에서 둘째부터면 단위 안에 둔다. 단위를 다음 쪽으로 밀어 남는
    높이는 세지 않는다(흘려 채운다). 꼬리는 제품의 채우기 그대로다.
    """
    extra = []
    total = fractions.Fraction(0)
    count = 0
    fresh = True
    for at in range(tail_at):
        unit = units[at]
        if unit.cache or unit.decl:
            total, count, fresh = fractions.Fraction(0), 0, True
            continue
        if unit.head:
            total, count, fresh = fractions.Fraction(0), 0, True
        total += fractions.Fraction(unit.height, unit.limit)
        first = not fresh
        while total > margin + count:
            extra.append((at, first, "gap %.2f>%.2f" % (total,
                                                        margin + count)))
            count += 1
            first = False
        fresh = False
    return extra + fill(units, tail_at)


def assemble(doc, bounds0, body, units, extra):
    """P₀ 경계에 추정 경계를 끼운 (쪽 라벨 열, 경계 열) — `refine` 의 끝부분.

    가른 표에서는 행 차례로 [그 행 머리의 추정 경계] · [그 행의 P₀ 안쪽 경계] ·
    [그 행 안의 추정 경계] 를 놓고 블록 안 차례(`inside`)를 다시 매긴다. 첫
    행 머리의 추정 경계는 블록 머리 경계다.
    """
    opened = {int(b.block[5:-1]): b for b in bounds0 if b.inside == 0}
    inner = collections.defaultdict(list)
    for bound in bounds0:
        if bound.inside:
            inner[int(bound.block[5:-1])].append(bound)
    added = collections.defaultdict(list)
    for at, is_head, text in extra:
        added[at].append((is_head, text))
    merged = []
    at = 0
    while at < len(units):
        index = units[at].block
        path = "body[%d]" % index
        lead = opened.get(index)
        inside = []
        while at < len(units) and units[at].block == index:
            unit = units[at]
            for is_head, text in added.get(at, ()):
                if not is_head:
                    continue
                bound = pages.Boundary(block=path, inside=0, page=0,
                                       source="estimated", sources=(text,))
                if unit.row:
                    inside.append(bound)
                else:
                    lead = bound
            inside.extend(
                bound for bound, entry in zip(inner[index], body[index])
                if unit.row is None or entry.row == unit.row)
            inside.extend(
                pages.Boundary(block=path, inside=0, page=0,
                               source="estimated", sources=(text,))
                for is_head, text in added.get(at, ()) if not is_head)
            at += 1
        if lead is not None:
            merged.append(lead)
        merged.extend(dataclasses.replace(bound, inside=order)
                      for order, bound in enumerate(inside, 1))
    page_no = 1
    renumber = []
    for item in merged:
        page_no = pages._advance(page_no, pages._kind_of(
            [(item.source, piece) for piece in item.sources]))
        renumber.append(dataclasses.replace(item, page=page_no))
    heads = {b.block: b for b in renumber if b.inside == 0}
    last = {}
    for bound in renumber:
        if bound.inside:
            last[bound.block] = bound.page
    labels = []
    page_no = 1
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if path in heads:
            page_no = heads[path].page
            source = heads[path].source
        elif labels:
            source = labels[-1].source
        else:
            source = "schema"
        end = last.get(path, page_no)
        labels.append(pages.PageLabel(path=path, page=page_no,
                                      span=(page_no, end), source=source))
        page_no = end
    return tuple(labels), tuple(renumber)


def usable(box) -> bool:
    """제품 `refine` 과 같다 — 쪽 기하가 모두 쓸 수 있을 때만 추정한다."""
    return all(frame.usable for frame in box.values()) if box else False


def gaps_of(units, extra, tail_at: int):
    """틈마다 (첫 단위, 끝 단위, 높이(쪽), 구역, 틈을 연 것, 더한 경계 열).

    틈을 연 것은 첫 단위 머리의 경계 갈래(`캐시` · `선언` — 캐시가 함께 실리면
    캐시)이거나 `문서 처음` · `꼬리 시작` · `단위 안 경계`(바로 앞 단위 안의
    경계)다.

    안에 P₀ 경계가 있는 단위는 어느 틈에도 들지 않는다. 그런 단위에서 민
    추정 머리 경계(안에 선언만 있는 단위)는 바로 앞 틈에 넣는다. 제품의 꼬리가
    시작하는 단위(`tail_at`)에서도 틈을 끊는다 — 구역 (나) 와 (다) 를 가른다.
    높이는 분수로 센다 — 한 쪽을 넘는가를 실수 오차 없이 가른다.
    """
    last_cache = max((at for at, unit in enumerate(units)
                      if unit.cache or unit.cached_head), default=-1)
    where = {}
    out = []
    current = None
    for at, unit in enumerate(units):
        if unit.cache or unit.decl:
            if current is not None:
                where[at] = current
            current = None
            continue
        if unit.head or current is None or at == tail_at:
            region = ("다" if at >= tail_at else
                      "나" if at >= last_cache else "가")
            start = ("캐시" if unit.cached_head else
                     "선언" if unit.head else
                     "문서 처음" if at == 0 else
                     "꼬리 시작" if at == tail_at else "단위 안 경계")
            current = dict(first=at, last=at, height=fractions.Fraction(0),
                           region=region, start=start, adds=[])
            out.append(current)
        current["last"] = at
        current["height"] += fractions.Fraction(unit.height, unit.limit)
        where[at] = current
    stray = 0
    for at, is_head, _ in extra:
        gap = where.get(at)
        if gap is None:
            stray += 1
            continue
        unit = units[at]
        inside_table = unit.table and not (is_head and not unit.row)
        gap["adds"].append((at, is_head, inside_table))
    return out, stray


# ── 원문에서 독립으로 — 기본 문단 스타일 ──────────────────────────────────


def part_bytes(path: str, name: str) -> Optional[bytes]:
    """묶음의 파트 하나 — 풀어 놓은 디렉터리도 읽는다. 없으면 `None`."""
    if os.path.isdir(path):
        full = os.path.join(path, *name.split("/"))
        if not os.path.isfile(full):
            return None
        with open(full, "rb") as handle:
            return handle.read()
    with zipfile.ZipFile(path) as archive:
        return archive.read(name) if name in archive.namelist() else None


def _local(name: str) -> str:
    return name.rsplit("}", 1)[-1]


def _kid(node, name: str):
    return next((child for child in node if _local(child.tag) == name), None)


def _val(node, name: str = "val") -> Optional[str]:
    if node is None:
        return None
    return next((value for key, value in node.attrib.items()
                 if _local(key) == name), None)


def default_style(path: str):
    """(기본 문단 스타일의 `sz`, 그 `rFonts@ascii`, `docDefaults` 의 `sz`).

    `word/styles.xml` 을 `zipfile` + `xml.etree` 로 읽는다 — 제품을 쓰지 않는다.
    기본 문단 스타일은 `w:default` 가 켜진 첫 문단 스타일이다. 이름공간은 보지
    않는다. 파트가 없거나 읽히지 않으면 모두 `None` 이다.
    """
    data = part_bytes(path, "word/styles.xml")
    if data is None:
        return None, None, None
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return None, None, None

    def size(holder):
        found = _kid(holder, "sz") if holder is not None else None
        got = _val(found)
        return int(got) if got is not None and got.isdigit() else None

    fallback = None
    defaults = _kid(root, "docDefaults")
    if defaults is not None:
        inner = _kid(defaults, "rPrDefault")
        fallback = size(_kid(inner, "rPr") if inner is not None else None)
    for node in root:
        if _local(node.tag) != "style":
            continue
        if (_val(node, "type") or "paragraph") != "paragraph":
            continue
        if _val(node, "default") not in ("1", "true", "on"):
            continue
        props = _kid(node, "rPr")
        fonts = _kid(props, "rFonts") if props is not None else None
        return size(props), _val(fonts, "ascii"), fallback
    return None, None, fallback


def app_version(path: str) -> str:
    """원문 `docProps/app.xml` 의 `AppVersion` — 없으면 `-`. 제품을 쓰지 않는다."""
    data = part_bytes(path, "docProps/app.xml")
    if data is None:
        return "-"
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return "-"
    found = _kid(root, "AppVersion")
    return (found.text or "-").strip() if found is not None else "-"


# ── E — 설명용 변형 (메모리) ──────────────────────────────────────────────

# Courier New 의 글꼴 메트릭 — unitsPerEm 2048 · 글자 폭 1229 · ascent 1705 ·
# descent 615. 이 문서 하나를 설명하는 값이고 제품에 넣자는 수가 아니다
MONO_ADVANCE = 1229 / 2048
LINE_GAP = (1705 + 615) / 2048


def _patched(patches, run):
    saved = {name: getattr(heights, name) for name in patches}
    for name, value in patches.items():
        setattr(heights, name, value)
    try:
        return run()
    finally:
        for name, value in saved.items():
            setattr(heights, name, value)


def e_patches(default_sz):
    """변형 넷 — 이름 → `heights` 에 바꿔 끼울 함수들."""
    base_size, base_ratio = heights._size, heights.em_ratio
    base_line = heights.line_height

    def size(para, scale, run=None):
        found = (stats._run_size(run, para) if run is not None
                 else stats.para_size(para))
        if found or not para.style.default or not default_sz:
            return base_size(para, scale, run)
        return default_sz

    def ratio(ch, ambiguous=0.5):
        got = base_ratio(ch, ambiguous)
        return got if got == 1.0 else MONO_ADVANCE

    def para_height(para, box, scale, decl, table=None):
        form = heights.effective(para, table, decl)
        room = max(box.width - heights._indent(form), 1)
        wide = heights.text_width(para, scale)
        first = max(heights._number(para.props.get("pPr/ind"),
                                    "firstLine") or 0, 0)
        head = max(room - first, 1)
        lines = 1 if wide <= head else 1 + math.ceil((wide - head) / room)
        gap = max(form.before or 0, 0) + max(form.after or 0, 0)
        return (lines * heights.line_height(form, heights._size(para, scale))
                + gap + heights.picture_height(para))

    return collections.OrderedDict((
        ("㉠ 기본 문단 스타일의 sz 를 읽는다", {"_size": size}),
        ("㉡ 좁은 글자의 폭을 0.6 em 으로 (고정폭 글꼴)", {"em_ratio": ratio}),
        ("㉢ 첫 줄 들여쓰기를 첫 줄 폭에서 깎는다",
         {"para_height": para_height}),
        ("㉣ 한 줄 높이에 글꼴의 줄 높이 계수 1.133",
         {"line_height": lambda form, sz: base_line(form, sz * LINE_GAP)}),
    ))


def kind_of(block) -> str:
    """최상위 블록의 종류 — 추정 높이를 가르는 눈."""
    if isinstance(block, ir0.Table):
        return "표"
    if isinstance(block, ir0.Sdt):
        return "Sdt"
    if block.text.strip():
        return "글자 문단"
    if heights.picture_height(block):
        return "그림만 문단"
    return "빈 문단"


def e_study(doc, labels, scale, tall, box, decl, style):
    """`E_DOC` 의 추정 높이 내역과 변형 — 글 줄의 열."""
    default_sz, font, fallback = style
    lines = []
    frame = box.get(0, heights.Frame(height=1, width=1))
    lines.append("쪽 기하(첫 블록의 절) — 쪽 높이 %d twip · 단 폭 %d twip · 단 %d"
                 % (frame.height, frame.width, frame.columns))
    by_kind = collections.Counter()
    high = collections.Counter()
    for index, block in enumerate(doc.body):
        by_kind[kind_of(block)] += 1
        high[kind_of(block)] += tall[index]
    lines.append("블록 종류별 — " + " · ".join(
        "%s %d개 %.2f쪽" % (kind, by_kind[kind], high[kind] / frame.height)
        for kind in sorted(by_kind)) + " · 합 %.2f쪽" % (
            sum(tall) / frame.height))
    chars = rows = gaps = 0
    source = collections.Counter()
    spacing = collections.Counter()
    line_high = collections.Counter()
    indented = 0
    for block in doc.body:
        if not isinstance(block, ir0.Paragraph) or not block.text.strip():
            continue
        form = heights.effective(block, None, decl)
        room = max(frame.width - heights._indent(form), 1)
        chars += len(block.text)
        rows += max(1, math.ceil(heights.text_width(block, scale) / room))
        gaps += max(form.before or 0, 0) + max(form.after or 0, 0)
        line_high[heights.line_height(form, heights._size(block,
                                                          scale))] += 1
        spacing["line %s · lineRule %s" % (form.line,
                                           form.line_rule or "없음")] += 1
        indented += bool(heights._number(block.props.get("pPr/ind"),
                                         "firstLine"))
        source["선언 사슬(런 · rStyle · pStyle)" if stats.para_size(block)
               else "D0 의 body_size" if getattr(scale.stat, "body_size",
                                               None)
               else "docDefaults" if scale.default_size
               else "고정값 20"] += 1
    lines.append("글자 문단 — 글자 %d · 추정 줄 수 합 %d · 앞뒤 간격 합 %d twip · "
                 "첫 줄 들여쓰기 선언 문단 %d" % (chars, rows, gaps, indented))
    lines.append("  추정기가 쓴 줄 높이(twip × 문단) — " + " · ".join(
        "%d × %d" % (key, line_high[key]) for key in sorted(line_high)))
    lines.append("  실효 줄 간격 선언 — " + " · ".join(
        "%s × %d" % (key, spacing[key]) for key in sorted(spacing)))
    lines.append("  추정기가 쓴 글자 크기의 출처(문단) — " + " · ".join(
        "%s %d" % (key, source[key]) for key in sorted(source)))
    lines.append("원문 styles.xml (독립으로 읽음) — 기본 문단 스타일의 sz %s · "
                 "글꼴 %s · docDefaults 의 sz %s"
                 % (default_sz, font or "-", fallback))

    def run():
        found = heights.heights(doc, scale)
        return (pages.refine(doc, labels.bounds0, scale)[2].pages,
                sum(found) / frame.height)

    plain_pages, plain_high = run()
    if plain_pages != labels.verdict.pages:
        raise Mismatch("E — 변형 없는 추정이 제품과 다르다")
    lines.append("")
    lines.append("| 변형 (메모리) | 혼자 넣은 쪽 수 | 추정 높이 합(쪽) | 앞의 것과 함께 "
                 "넣은 쪽 수 | 추정 높이 합(쪽) |")
    lines.append("|---|---:|---:|---:|---:|")
    lines.append("| 없음 (제품) | %d | %.2f | %d | %.2f |"
                 % (plain_pages, plain_high, plain_pages, plain_high))
    stacked = {}
    for name, patch in e_patches(default_sz).items():
        alone = _patched(patch, run)
        stacked.update(patch)
        both = _patched(dict(stacked), run)
        lines.append("| %s | %d | %.2f | %d | %.2f |"
                     % (name, alone[0], alone[1], both[0], both[1]))
    return lines


def size_census(doc, scale, style):
    """기본 문단 스타일의 `sz` 를 읽지 않아 다른 크기로 센 글자 문단의 수.

    글자가 있는 문단(표 안 포함) 가운데 — 기본 문단 스타일이 걸리고
    (`StyleRef.default`) 런 · 스타일 사슬이 크기를 말하지 않아 추정기가 폴백으로
    내려간 것. 기본 문단 스타일의 `sz` 가 폴백보다 크면 `작게`(우리 글자가
    작다), 작으면 `크게`, 같으면 `같게` 다.
    """
    default_sz = style[0]
    count = collections.Counter()
    for block in doc.body:
        for para, _ in heights._every(block):
            if not para.text.strip():
                continue
            count["글자 문단"] += 1
            if not para.style.default or stats.para_size(para):
                continue
            count["폴백"] += 1
            if default_sz is None:
                count["선언 없음"] += 1
                continue
            used = heights._size(para, scale)
            count["작게" if default_sz > used else
                  "크게" if default_sz < used else "같게"] += 1
    return count


# ── 한 문서 ──────────────────────────────────────────────────────────────


def top_page(markdown: str) -> int:
    """출력 표지(두 꼴)가 보인 가장 큰 쪽 — 표지가 없으면 1."""
    marks, _ = Q.markers(markdown)
    return max((last for _, last, _ in marks), default=1)


def shown(doc, labels, labels1, read) -> int:
    """바꾼 쪽 라벨로 M · E 를 다시 돌린 출력의 가장 큰 쪽."""
    result = materialize.apply(labels.refined, labels.tables,
                               dla_walk.tables(doc), pages=labels1)
    out = emit.render(doc, labels, result, prefix="media", read=read)
    return top_page(out.markdown)


def check(ok: bool, name: str, path: str) -> None:
    if not ok:
        raise Mismatch("%s — %s" % (name, Q.short(path)))


def unit_name(unit: Unit) -> str:
    if unit.row is None:
        return "body[%d]" % unit.block
    return "body[%d]행%d" % (unit.block, unit.row)


def _columns(found) -> str:
    return ",".join(str(col) for col in found)


def a_lines(found):
    """A 의 증거 줄 — 이웃한 두 행에 캐시가 있는 곳마다."""
    return ["  body[%d] 표 %s · 행 %d → %d · %s · 앞 행 캐시 열 %s (넘김 %d · "
            "문단 가운데 캐시 %s) · 다음 행 캐시 열 %s (넘김 %d · 모두 칸의 첫 글자 "
            "앞 %s · 앞 행의 마지막 넘김을 적은 열과 %s)%s"
            % (item["block"], item["table"], item["row"] - 1, item["row"],
               item["kind"], _columns(item["above_cols"]),
               item["above_turns"], "있음" if item["above_mid"] else "없음",
               _columns(item["below_cols"]), item["below_turns"],
               "예" if item["lead"] else "아니오",
               "안 겹침" if item["apart_last"] else "겹침",
               " · 이어진 자리" if item["chain"] and item["kind"] == "자리"
               else "") for item in found]


def gap_lines(doc, units, gaps, every: bool):
    """틈의 내역 줄. `every` 가 거짓이면 한 쪽을 넘거나 경계를 더한 틈만."""
    lines = []
    for gap in gaps:
        if not every and gap["height"] <= 1 and not gap["adds"]:
            continue
        kinds = collections.Counter()
        picture = boxed = 0.0
        floating = boxes = 0
        for unit in units[gap["first"]:gap["last"] + 1]:
            if unit.row is not None:
                kinds["표의 행"] += 1
                continue
            block = doc.body[unit.block]
            kinds[kind_of(block)] += 1
            if isinstance(block, ir0.Paragraph):
                picture += heights.picture_height(block) / unit.limit
                floating += sum(
                    1 for item in block.inlines
                    if isinstance(item, (ir0.Drawing, ir0.Chart))
                    and item.anchored)
            if getattr(block, "origin", "") == "textbox":
                boxes += 1
                boxed += unit.height / unit.limit
        adds = ["%s %s(%s)" % (
            unit_name(units[at]), "머리" if is_head else "안",
            "표의 행" if units[at].row is not None
            else kind_of(doc.body[units[at].block]))
            for at, is_head, _ in gap["adds"]]
        opener = units[gap["first"]]
        lines.append(
            "  틈 %s ~ %s · %.2f쪽 · 구역 (%s) · 연 것 %s · 첫 단위 %s · 단위 "
            "%d — %s · 인라인 그림 높이 %.2f쪽 · 떠 있는 그림 %d · 글상자에서 "
            "펼친 블록 %d (%.2f쪽) → 더한 경계 %d%s"
            % (unit_name(opener), unit_name(units[gap["last"]]),
               gap["height"], gap["region"], gap["start"],
               "표의 행" if opener.row is not None
               else kind_of(doc.body[opener.block]),
               gap["last"] - gap["first"] + 1,
               " · ".join("%s %d" % (kind, kinds[kind])
                          for kind in sorted(kinds)),
               picture, floating, boxes, boxed, len(adds),
               ": " + " · ".join(adds) if adds else ""))
    return lines


def study(path: str):
    """한 문서의 셈. 원문 글자를 담지 않는다."""
    doc = parse.parse(path)
    name = Q.short(path)

    def read(target, src=path):
        return parse.part(src, target)

    labels, markdown = Q.chain(doc, read)
    told = labels.verdict
    base = top_page(markdown)
    check(convert(path)[0] == markdown, "⑤ convert", path)
    check(base == told.pages, "⑤ 가장 큰 쪽", path)
    for block in doc.body:
        check([(id(p), r, c) for p, r, c, _ in walk(block)]
              == [(id(p), r, c) for p, r, c in pages._paragraphs(block)],
              "① walk", path)
    head, body = signals(doc)
    check((plain(head), plain(body)) == pages._signals(doc), "② 신호", path)
    check(label_from(doc, head, body) == labels.bounds0, "③ P₀", path)
    scale = heights.Scale(stat=labels.stats, default_size=doc.default_size)
    tall = heights.heights(doc, scale)
    box = heights.frames(doc)
    decl = heights.declarations(doc)
    ok = usable(box)
    units = units_of(doc, head, body, tall, box, scale, decl, rows=False)
    extra = fill(units, pages._tail_start(labels.bounds0)) if ok else []
    check(assemble(doc, labels.bounds0, body, units, extra)
          == (labels.pages1, labels.bounds1), "③ P₁", path)
    cached = any(e.source == "cached" for found in (head, body)
                 for entries in found.values() for e in entries)

    a_found, drops, a_count = a_study(doc)
    b_trace = []
    multi = any(frame.columns >= 2 for frame in box.values())
    done = {}

    def variant(a_name: str, use_b: bool, c_kind):
        """고칠 안을 넣은 셈. 넣을 것이 없는 안은 끈 것과 같다 — 한 번만 센다."""
        drop = drops.get(a_name) or {}
        key = (a_name if drop else "", use_b and multi, c_kind)
        if key in done:
            return done[key]
        doc_v = a_apply(doc, drop)
        head_v, body_v = signals(doc_v)
        if drop:
            check((plain(head_v), plain(body_v)) == pages._signals(doc_v),
                  "② 신호 (A 를 넣은 사본)", path)
        out = {"b": collections.Counter()}
        if key[1]:
            out["b"] = b_apply(doc_v, head_v, body_v, box,
                               None if drop or c_kind else b_trace)
        bounds0 = label_from(doc_v, head_v, body_v)
        if c_kind is not None:
            found = units_of(doc_v, head_v, body_v, tall, box, scale, decl,
                             rows=True)
            tail = pages._tail_start(bounds0)
            tail_at = next((at for at, unit in enumerate(found)
                            if unit.block >= tail), len(found))
            more = [] if not ok else (fill(found, 0) if c_kind == "C" else
                                      fill_margin(found, tail_at, c_kind))
            labels1, bounds1 = assemble(doc_v, bounds0, body_v, found, more)
            out.update(units=found, extra=more, tail_at=tail_at)
        elif key == ("", False, None):
            labels1, bounds1 = labels.pages1, labels.bounds1
        else:
            labels1, bounds1, _ = pages.refine(doc_v, bounds0, scale)
        out.update(bounds0=bounds0, bounds1=bounds1, labels1=labels1,
                   pages=(base if labels1 == labels.pages1
                          else shown(doc, labels, labels1, read)),
                   ends=max((mark.span[1] for mark in labels1), default=1))
        done[key] = out
        return out

    got = {name: variant(*spec) for name, spec in VARIANTS.items()}
    if not cached:
        check((got["C"]["labels1"], got["C"]["bounds1"])
              == (labels.pages1, labels.bounds1), "⑦ 캐시 없는 문서의 C", path)

    units_c, extra_c = got["C"]["units"], got["C"]["extra"]
    gaps, stray = gaps_of(units_c, extra_c, got["C"]["tail_at"])
    # 최상위 표마다 (블록, 행 수, 표 안 캐시, 캐시 경계, 추정 높이(쪽))
    tables = [(index, len(block.rows),
               sum(len(para.page_marks) for para, _, _, _ in walk(block)),
               sum(1 for e in body[index] if e.source == "cached")
               + any(e.source == "cached" for e in head[index]),
               tall[index] / box.get(index, heights.Frame(
                   height=1, width=1)).height)
              for index, block in enumerate(doc.body)
              if isinstance(block, ir0.Table)]
    style = default_style(path)

    lines = {}
    if name in A_DOCS:
        lines["A"] = a_lines(a_found) + [
            "  → %s: P₀ 경계 %d → %d · 쪽 %d → %d"
            % (key, len(labels.bounds0), len(got[key]["bounds0"]), base,
               got[key]["pages"]) for key in A_RULES]
    if name in B_DOCS:
        lines["B"] = ["  절 %d · 단 %d · 이 절이 끝나는 블록 %s"
                      % (k, section.columns,
                         "본문 끝" if section.at < 0 else "body[%d]"
                         % section.at)
                      for k, section in enumerate(doc.sections)] + [
            "  body[%d] %s · %d번째 / 단 %d → %s"
            % (index, "머리" if is_head else "안", run, columns,
               "쪽 넘김으로 남김" if kept else "단 넘김으로 뺌")
            for index, is_head, run, columns, kept in b_trace] + [
            "  → P₁ 경계 %d → %d · 쪽 %d → %d"
            % (len(labels.bounds1), len(got["B"]["bounds1"]), base,
               got["B"]["pages"])]
    if name in C_DOCS + (D_DOC,):
        key = "D" if name == D_DOC else "C"
        lines[key] = [
            "  body[%d] 표 · 행 %d · 표 안 캐시 %d (경계 %d) · 추정 높이 %.2f쪽"
            % item for item in tables]
        lines[key] += gap_lines(doc, units_c, gaps, every=name == D_DOC)
        lines[key].append(
            "  → 추정 경계 %d → %d · P₁ 경계 %d → %d · 쪽 %d → %d · 문턱을 "
            "둔 쪽 수 — %s"
            % (sum(1 for b in labels.bounds1 if b.source == "estimated"),
               len(extra_c), len(labels.bounds1), len(got["C"]["bounds1"]),
               base, got["C"]["pages"], " · ".join(
                   "%s %d" % (key[2:], got[key]["pages"]) for key in VARIANTS
                   if key.startswith("C 문턱"))))
    if name == E_DOC:
        lines["E"] = e_study(doc, labels, scale, tall, box, decl, style)

    return dict(
        path=path, name=name, base=base, prov=told.provenance, geometry=ok,
        app=app_version(path),
        cached=cached, blocks=len(doc.body),
        paras=sum(1 for block in doc.body for _ in walk(block)),
        var={key: item["pages"] for key, item in got.items()},
        ends={key: item["ends"] for key, item in got.items()},
        a=dict(found=a_found, count=a_count,
               p0={key: len(labels.bounds0) - len(got[key]["bounds0"])
                   for key in A_RULES},
               p1={key: len(labels.bounds1) - len(got[key]["bounds1"])
                   for key in A_RULES}),
        b=dict(count=got["B"]["b"],
               emptied=cached and not any(
                   pages._is_cache(bound) for bound in got["B"]["bounds1"]),
               p1=len(labels.bounds1) - len(got["B"]["bounds1"])),
        c=dict(gaps=[(gap["region"], gap["height"],
                      sum(1 for _, _, inside in gap["adds"] if inside),
                      sum(1 for _, _, inside in gap["adds"] if not inside))
                     for gap in gaps],
               stray=stray, tables=[item[1:] for item in tables],
               split=len({unit.block for unit in units_c
                          if unit.row is not None}),
               skipped=sum(1 for unit in units_c
                           if unit.cache and unit.height > unit.limit),
               sdt=sum(1 for index, block in enumerate(doc.body)
                       if isinstance(block, ir0.Sdt)
                       and any(e.source == "cached" for e in body[index])),
               now=sum(1 for b in labels.bounds1 if b.source == "estimated"),
               then={key: len(item["extra"]) for key, item in got.items()
                     if "extra" in item},
               differs=got["C"]["bounds1"] != labels.bounds1),
        sz=dict(count=size_census(doc, scale, style), style=style),
        lines=lines)


# ── 기준 ─────────────────────────────────────────────────────────────────


def _digest(name: str) -> str:
    with open(name, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()[:16]


def load_lo(name: str, paths):
    """LibreOffice 표 — ({경로: 쪽 수}, {경로: 표의 우리 쪽}, 줄 수, 짝 없는 줄).

    표의 `doc` 열은 파일 이름의 앞 16 글자다. 목록의 경로 둘 이상과 짝이면
    멈춘다. 목록에 없는 줄은 세고 넘어간다.
    """
    by_key = collections.defaultdict(list)
    for path in paths:
        by_key[os.path.basename(Q._nfc(path))[:16]].append(path)
    with open(name, encoding="utf-8") as handle:
        cells = [line.rstrip("\n").split("\t") for line in handle
                 if line.strip()]
    doc, ours, value = (cells[0].index(key) for key in ("doc", "ours",
                                                        "libreoffice"))
    out, told = {}, {}
    lost = 0
    for line in cells[1:]:
        found = by_key.get(line[doc], [])
        if len(found) > 1:
            raise SystemExit("LibreOffice 표의 %s 가 목록의 경로 %d 개와 짝이다"
                             % (line[doc], len(found)))
        if not found:
            lost += 1
            continue
        out[found[0]] = int(line[value])
        told[found[0]] = int(line[ours])
    return out, told, len(cells) - 1, lost


def load_word(name: str, paths):
    """Word 실측 표 — ({경로: 쪽 수}, {경로: 표의 우리 쪽}, 줄 수, 정수 아닌 줄,
    짝 없는 줄).

    열은 묶음 · 경로 · 우리 쪽 · Pages · 판정 · Word 실측 · 읽은 값들 · 초다.
    `#` 로 시작하는 줄은 건너뛴다. 목록에 없는 경로는 세고 넘어간다.
    """
    known = {Q._nfc(path): path for path in paths}
    out, told = {}, {}
    total = odd = lost = 0
    with open(name, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.rstrip("\n").split("\t")
            total += 1
            path = known.get(Q._nfc(cells[1]))
            if path is None:
                lost += 1
                continue
            told[path] = int(cells[2])
            if cells[5].isdigit():
                out[path] = int(cells[5])
            else:
                odd += 1
    return out, told, total, odd, lost


def direction(before: int, after: int, ref: int) -> str:
    """고칠 안 하나가 한 문서를 기준에 대해 어느 쪽으로 옮겼는가."""
    was, now = abs(before - ref), abs(after - ref)
    if now < was:
        return "가까워짐"
    if now > was:
        return "멀어짐"
    return "그대로" if after == before else "거리 같음"


_ARROW = {"가까워짐": "가", "멀어짐": "멀", "거리 같음": "같", "그대로": "="}


def arrows(row, variant: str, refs) -> str:
    """기준 셋에 대한 방향 — `가/멀/-` 꼴 (Pages / LibreOffice / Word 실측)."""
    return "/".join(
        _ARROW[direction(row["base"], row["var"][variant],
                         refs[name][row["path"]])]
        if row["path"] in refs[name] else "-" for name in REFS)


def ref_cells(row, refs) -> str:
    return " | ".join(str(refs[name].get(row["path"], "-")) for name in REFS)


# ── 글로 적기 ────────────────────────────────────────────────────────────


def section_refs(rows, refs, write) -> None:
    write("## 0. 고치기 전 — 기준마다 우리 쪽 수와의 차이")
    write("")
    write("| 기준 | 문서 | 우리 < 기준 | 같음 | 우리 > 기준 | ±1 안 | 차이 절댓값 합 |")
    write("|---|---:|---:|---:|---:|---:|---:|")
    for name in REFS:
        part = [row["base"] - refs[name][row["path"]] for row in rows
                if row["path"] in refs[name]]
        write("| %s | %d | %d | %d | %d | %d | %d |" % (
            name, len(part), sum(1 for d in part if d < 0),
            sum(1 for d in part if d == 0), sum(1 for d in part if d > 0),
            sum(1 for d in part if abs(d) <= 1), sum(abs(d) for d in part)))
    write("")
    write("기준끼리 (둘 다 값이 있는 문서) —")
    for one, two in (("Pages", "Word 실측"), ("Pages", "LibreOffice"),
                     ("LibreOffice", "Word 실측")):
        part = [refs[one][path] - refs[two][path] for path in refs[one]
                if path in refs[two]]
        write("  %s 와 %s: 문서 %d · 같음 %d · ±1 안 %d · 그 밖 %d"
              % (one, two, len(part), sum(1 for d in part if d == 0),
                 sum(1 for d in part if abs(d) <= 1),
                 sum(1 for d in part if abs(d) > 1)))
    write("")


def tally_cells(rows, ref, variant: str) -> str:
    """양방향 표의 칸들 — 문서 · 가까워짐 · 그대로 · 거리 같음 · 멀어짐 · 맞음 ·
    ±1 안 · 차이 절댓값 합 (뒤 셋은 앞 → 뒤)."""
    part = [(row["base"], row["var"][variant], ref[row["path"]])
            for row in rows if row["path"] in ref]
    tally = collections.Counter(direction(*item) for item in part)
    return "%d | %d | %d | %d | %d | %d → %d | %d → %d | %d → %d" % (
        len(part), tally["가까워짐"], tally["그대로"], tally["거리 같음"],
        tally["멀어짐"], sum(1 for b, _, r in part if b == r),
        sum(1 for _, v, r in part if v == r),
        sum(1 for b, _, r in part if abs(b - r) <= 1),
        sum(1 for _, v, r in part if abs(v - r) <= 1),
        sum(abs(b - r) for b, _, r in part),
        sum(abs(v - r) for _, v, r in part))


def section_effect(rows, refs, write) -> None:
    write("## 1. 고칠 안의 양방향 효과 — 요약")
    write("")
    write("고칠 안마다 쪽 수가 바뀌는 문서 (분모 %d) — %s" % (
        len(rows), " · ".join(
            "%s %d" % (variant, sum(1 for row in rows
                                    if row["var"][variant] != row["base"]))
            for variant in VARIANTS)))
    for name in REFS:
        level = [row for row in rows
                 if refs[name].get(row["path"]) == row["base"]]
        write("지금 우리 = %s 인 문서 %d 가운데 쪽 수가 바뀌는 문서 — %s" % (
            name, len(level), " · ".join(
                "%s %d" % (variant, sum(
                    1 for row in level
                    if row["var"][variant] != row["base"]))
                for variant in VARIANTS)))
    write("")
    write("`그대로` 는 쪽 수가 안 바뀐 문서, `거리 같음` 은 쪽 수는 바뀌었는데 "
          "기준과의 거리가 같은 문서다. `맞음` 은 기준과 같은 문서 수다. Word "
          "실측 표는 머리의 `표의 우리 쪽 = Pages 인 줄` 수가 말하듯 우리 ≠ "
          "Pages 인 문서에서 고른 것이다 — 지금 Pages 와 맞는 문서가 고칠 안으로 "
          "틀어지는지는 Pages 줄에서만 보인다.")
    write("")
    write("| 고칠 안 | 기준 | 문서 | 가까워짐 | 그대로 | 거리 같음 | 멀어짐 | 맞음 "
          "앞 → 뒤 | ±1 안 앞 → 뒤 | 차이 절댓값 합 앞 → 뒤 |")
    write("|---|---|---:|---:|---:|---:|---:|---|---|---|")
    for variant in VARIANTS:
        for name in REFS:
            write("| %s | %s | %s |" % (variant, name, tally_cells(
                rows, refs[name], variant)))
    write("")


def _doc_table(rows, refs, variants, extra, write) -> None:
    """문서별 표 — 문서 · 곁 칸들 · 우리 · 고칠 안들 · 기준 셋 · 안마다의 방향."""
    write("| 문서 | %s | 우리 | %s | Pages | LibreOffice | Word 실측 | %s |" % (
        " | ".join(name for name, _ in extra), " | ".join(variants),
        " | ".join("%s 의 방향 (P/L/W)" % name for name in variants)))
    write("|---|%s---:|%s---:|---:|---:|%s"
          % ("---|" * len(extra), "---:|" * len(variants),
             "---|" * len(variants)))
    for row in rows:
        write("| %s | %s | %d | %s | %s | %s |" % (
            row["name"], " | ".join(str(get(row)) for _, get in extra),
            row["base"],
            " | ".join(str(row["var"][name]) for name in variants),
            ref_cells(row, refs),
            " | ".join(arrows(row, name, refs) for name in variants)))
    write("")


def _evidence(rows, key: str, names, write) -> None:
    for name in names:
        for row in rows:
            if row["name"] == name and key in row["lines"]:
                write("증거 %s — 우리 %d" % (name, row["base"]))
                for line in row["lines"][key]:
                    write(line)
                write("")


def section_a(rows, refs, write) -> None:
    write("## 2. A — F-144 · 표에서 한 넘김이 두 행에 기록된다")
    write("")
    total = collections.Counter()
    for row in rows:
        total.update(row["a"]["count"])
    found = [(row, item) for row in rows for item in row["a"]["found"]]
    write("표 안 캐시 — 문서 %d · 표 %d (그 가운데 중첩 표 %d) · 캐시가 있는 행 %d "
          "· 캐시 %d" % (sum(1 for row in rows if row["a"]["count"]["캐시"]),
                       total["표"], total["중첩 표"], total["행"],
                       total["캐시"]))
    write("이웃한 두 행에 모두 캐시가 있는 곳 %d · 문서 %d"
          % (len(found), len({row["path"] for row, _ in found})))
    write("")
    write("| 갈래 | 곳 | 문서 |")
    write("|---|---:|---:|")

    def line(label, test):
        part = [row["path"] for row, item in found if test(item)]
        write("| %s | %d | %d |" % (label, len(part), len(set(part))))

    def spot(item):
        return item["kind"] == "자리"

    line("**자리** — 다음 행의 캐시가 모두 문단 머리 · 앞 행의 캐시 열과 겹치지 "
         "않는다", spot)
    line("└ 다음 행의 캐시가 모두 칸의 첫 글자 앞",
         lambda item: spot(item) and item["lead"])
    line("└ 앞 행에 문단 가운데 캐시가 있다",
         lambda item: spot(item) and item["above_mid"])
    line("└ 앞 행의 캐시도 모두 문단 머리",
         lambda item: spot(item) and not item["above_mid"])
    line("└ 이어진 자리 (앞 행도 자리)",
         lambda item: spot(item) and item["chain"])
    line("└ 다음 행에 칸 안 순서 1 이상인 캐시가 있다",
         lambda item: spot(item) and item["deep"])
    line("열 겹침 — 다음 행이 모두 문단 머리인데 앞 행의 캐시 열과 겹친다",
         lambda item: item["kind"] == "열 겹침")
    line("└ 모두 칸의 첫 글자 앞이고 앞 행의 **마지막 넘김**을 적은 열과는 겹치지 "
         "않는다 (A″ 가 더 접는 곳)",
         lambda item: item["kind"] == "열 겹침" and item["lead"]
         and item["apart_last"])
    line("문단 가운데 — 열은 겹치지 않는데 다음 행에 문단 가운데 캐시가 있다",
         lambda item: item["kind"] == "문단 가운데")
    line("둘 다 아님", lambda item: item["kind"] == "둘 다 아님")
    write("")
    for name, rule in A_RULES.items():
        hit = [row for row in rows
               if any(rule(item) for item in row["a"]["found"])]
        write("고칠 안 %s — 자리 %d · 문서 %d · 줄어드는 경계: P₀ %d · P₁ %d · 쪽 "
              "수가 바뀌는 문서 %d · 그 문서들의 쪽 수 합 %d → %d"
              % (name, sum(1 for _, item in found if rule(item)), len(hit),
                 sum(row["a"]["p0"][name] for row in rows),
                 sum(row["a"]["p1"][name] for row in rows),
                 sum(1 for row in rows if row["var"][name] != row["base"]),
                 sum(row["base"] for row in hit),
                 sum(row["var"][name] for row in hit)))
    write("")
    _evidence(rows, "A", A_DOCS, write)
    near = [row for row in rows if row["a"]["found"]]
    write("### 이웃한 두 행에 캐시가 있는 문서 — 전부 (%d)" % len(near))
    write("")
    _doc_table(near, refs, tuple(A_RULES), tuple(
        ("%s 자리" % name, lambda row, rule=rule: sum(
            1 for item in row["a"]["found"] if rule(item)))
        for name, rule in A_RULES.items()) + (
        ("이웃한 두 행", lambda row: len(row["a"]["found"])),
        ("판정", lambda row: row["prov"])), write)


def section_b(rows, refs, write) -> None:
    write("## 3. B — F-145 · 다단 구역에서는 단마다 캐시가 남는다")
    write("")
    multi = [row for row in rows if row["b"]["count"]["구역"]]
    total = collections.Counter()
    for row in multi:
        total.update(row["b"]["count"])
    spread = sorted((key for key in total if key.startswith("단 ")
                     and key[2:].isdigit()), key=lambda key: int(key[2:]))
    write("다단 구역(`columns ≥ 2` · 블록이 하나라도 든 절)이 있는 문서 %d · 구역 "
          "%d (%s) · 그 안의 최상위 블록 %d"
          % (len(multi), total["구역"],
             " · ".join("%s %d" % (key, total[key]) for key in spread),
             total["블록"]))
    write("그 구역 안 최상위 문단의 단 나눔 선언 %d · 그 선언이 든 문단 %d (문서 "
          "%d) · 그 가운데 캐시가 따른 것 %d"
          % (total["단 나눔 선언"], total["단 나눔 문단"],
             sum(1 for row in multi if row["b"]["count"]["단 나눔 문단"]),
             total["캐시가 따른 단 나눔 문단"]))
    inside = [row for row in multi
              if row["b"]["count"]["캐시 머리"] + row["b"]["count"]["캐시 안"]]
    write("그 구역 안의 경계 — 캐시만 실린 경계 %d (머리 %d · 블록 안 %d · 문서 "
          "%d) · 선언 경계 %d (머리 %d — 그 가운데 캐시가 함께 실린 것 %d · 블록 "
          "안 %d)"
          % (total["캐시 머리"] + total["캐시 안"], total["캐시 머리"],
             total["캐시 안"], len(inside),
             total["선언 머리"] + total["선언 안"], total["선언 머리"],
             total["선언 머리에 실린 캐시"], total["선언 안"]))
    gone = total["뺀 머리"] + total["뺀 안"]
    write("고칠 안 B — 단 넘김으로 뺀 캐시 경계 %d (머리 %d · 블록 안 %d) · 쪽 "
          "넘김으로 남긴 것 %d · 뺀 것이 있는 문서 %d · 캐시가 모두 빠져 캐시 "
          "없는 문서가 된 것 %d · 쪽 수가 바뀌는 문서 %d · 캐시만 실린 경계가 "
          "있는 문서들의 쪽 수 합 %d → %d"
          % (gone, total["뺀 머리"], total["뺀 안"],
             total["캐시 머리"] + total["캐시 안"] - gone,
             sum(1 for row in multi if row["b"]["count"]["뺀 머리"]
                 + row["b"]["count"]["뺀 안"]),
             sum(1 for row in multi if row["b"]["emptied"]),
             sum(1 for row in rows if row["var"]["B"] != row["base"]),
             sum(row["base"] for row in inside),
             sum(row["var"]["B"] for row in inside)))
    write("")
    _evidence(rows, "B", B_DOCS, write)
    write("### 다단 구역이 있는 문서 — 전부 (%d)" % len(multi))
    write("")
    _doc_table(multi, refs, ("B",), (
        ("AppVersion", lambda row: row["app"]),
        ("구역", lambda row: row["b"]["count"]["구역"]),
        ("단 수", lambda row: ",".join(
            key[2:] for key in sorted(row["b"]["count"])
            if key.startswith("단 ") and key[2:].isdigit())),
        ("캐시 경계 (머리 · 안)", lambda row: "%d · %d" % (
            row["b"]["count"]["캐시 머리"], row["b"]["count"]["캐시 안"])),
        ("뺀 것", lambda row: row["b"]["count"]["뺀 머리"]
         + row["b"]["count"]["뺀 안"]),
        ("단 나눔 문단 (캐시가 따른 것)", lambda row: "%d (%d)" % (
            row["b"]["count"]["단 나눔 문단"],
            row["b"]["count"]["캐시가 따른 단 나눔 문단"])),
        ("판정", lambda row: row["prov"]),
    ), write)


_BUCKETS = (("1쪽 이하", 0, 1), ("1 ~ 2쪽", 1, 2), ("2 ~ 5쪽", 2, 5),
            ("5쪽 넘음", 5, float("inf")))
_STEPS = (("1 ~ 1.25쪽", 1, 1.25), ("1.25 ~ 1.5쪽", 1.25, 1.5),
          ("1.5 ~ 2쪽", 1.5, 2), ("2 ~ 3쪽", 2, 3),
          ("3쪽 넘음", 3, float("inf")))


def section_c(rows, refs, write) -> None:
    write("## 4. C — F-146 · 틈 추정")
    write("")
    cached = [row for row in rows if row["cached"]]
    write("캐시 문서(신호 어디든 캐시) %d · 그 가운데 쪽 기하를 쓸 수 없어 추정하지 "
          "않는 문서 %d · 안에 캐시가 있는 최상위 `Sdt` 블록 %d (가르지 않았다)"
          % (len(cached), sum(1 for row in cached if not row["geometry"]),
             sum(row["c"]["sdt"] for row in cached)))
    write("")
    write("### 4-1. 캐시 문서의 최상위 표 — 행 수 · 표 안 캐시 · 추정 높이")
    write("")
    write("| 추정 높이 | 표 | 문서 | 행 | 표 안 캐시 | 캐시 경계 | 추정 높이 합(쪽) | "
          "캐시 경계가 없는 표 | 캐시 경계가 높이(쪽 · 내림)보다 적은 표 |")
    write("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for label, low, high in _BUCKETS:
        part = [(row["path"], item) for row in cached
                for item in row["c"]["tables"] if low < item[3] <= high
                or (low == 0 and item[3] == 0)]
        write("| %s | %d | %d | %d | %d | %d | %.1f | %d | %d |" % (
            label, len(part), len({path for path, _ in part}),
            sum(item[0] for _, item in part),
            sum(item[1] for _, item in part),
            sum(item[2] for _, item in part),
            sum(item[3] for _, item in part),
            sum(1 for _, item in part if not item[2]),
            sum(1 for _, item in part if item[2] < int(item[3]))))
    write("")
    write("### 4-2. 틈 — 캐시 문서")
    write("")
    write("`더할 경계` 는 C 가 그 구역에 두는 추정 경계다. (다) 는 제품이 이미 "
          "추정하는 구역이라 그 수에 제품의 지금 추정 경계 %d 이 들어 있다."
          % sum(row["c"]["now"] for row in cached))
    write("")
    write("| 구역 | 틈 | 문서 | 한 쪽을 넘는 틈 | 문서 | 더할 경계 | 표 안 | 표 밖 |")
    write("|---|---:|---:|---:|---:|---:|---:|---:|")
    names = (("가", "(가) 마지막 캐시 앞"),
             ("나", "(나) 마지막 캐시 뒤 · 제품의 꼬리 앞 (같은 표 안)"),
             ("다", "(다) 제품의 꼬리"))
    for key, label in names:
        part = [(row["path"], gap) for row in cached
                for gap in row["c"]["gaps"] if gap[0] == key]
        over = [(path, gap) for path, gap in part if gap[1] > 1]
        write("| %s | %d | %d | %d | %d | %d | %d | %d |" % (
            label, len(part), len({path for path, _ in part}), len(over),
            len({path for path, _ in over}),
            sum(gap[2] + gap[3] for _, gap in part),
            sum(gap[2] for _, gap in part), sum(gap[3] for _, gap in part)))
    write("")
    wide = [gap for row in cached for gap in row["c"]["gaps"]
            if gap[0] in ("가", "나") and gap[1] > 1]
    write("한 쪽을 넘는 틈의 높이 분포 — (가) · (나) %d: %s"
          % (len(wide), " · ".join(
              "%s %d" % (label, sum(1 for gap in wide
                                    if low < gap[1] <= high))
              for label, low, high in _STEPS)))
    write("틈의 높이가 한 쪽 이하인데 경계를 더한 틈 %d · 어느 틈에도 들지 않은 "
          "추정 경계 %d · 안에 캐시가 있어 추정하지 않은 단위 가운데 높이가 한 "
          "쪽을 넘는 것 %d (문서 %d)"
          % (sum(1 for row in cached for gap in row["c"]["gaps"]
                 if gap[1] <= 1 and gap[2] + gap[3]),
             sum(row["c"]["stray"] for row in cached),
             sum(row["c"]["skipped"] for row in cached),
             sum(1 for row in cached if row["c"]["skipped"])))
    hit = [row for row in rows if row["c"]["differs"]]
    kinds = tuple(name for name in VARIANTS if name.startswith("C"))
    for name in kinds:
        write("고칠 안 %s — 추정 경계: 제품 %d → %d (캐시 문서) · 쪽 수가 바뀌는 "
              "문서 %d · C 로 경계가 달라지는 문서 %d 의 쪽 수 합 %d → %d"
              % (name, sum(row["c"]["now"] for row in cached),
                 sum(row["c"]["then"][name] for row in cached),
                 sum(1 for row in rows if row["var"][name] != row["base"]),
                 len(hit), sum(row["base"] for row in hit),
                 sum(row["var"][name] for row in hit)))
    write("")
    write("### 4-3. 판정별 — C 갈래의 양방향 (캐시 문서)")
    write("")
    write("| 고칠 안 | 판정 | 기준 | 문서 | 가까워짐 | 그대로 | 거리 같음 | 멀어짐 | "
          "맞음 앞 → 뒤 | ±1 안 앞 → 뒤 | 차이 절댓값 합 앞 → 뒤 |")
    write("|---|---|---|---:|---:|---:|---:|---:|---|---|---|")
    for name in kinds:
        for prov in ("cached", "cached_low"):
            part = [row for row in cached if row["prov"] == prov]
            for ref in REFS:
                write("| %s | %s | %s | %s |" % (
                    name, prov, ref, tally_cells(part, refs[ref], name)))
    write("")
    _evidence(rows, "C", C_DOCS, write)
    write("### 4-4. C 로 경계가 달라지는 문서 — 전부 (%d)" % len(hit))
    write("")
    _doc_table(hit, refs, kinds, (
        ("한 쪽을 넘는 틈 (가 · 나)", lambda row: sum(
            1 for gap in row["c"]["gaps"]
            if gap[0] in ("가", "나") and gap[1] > 1)),
        ("추정 경계 제품 → C", lambda row: "%d → %d" % (
            row["c"]["now"], row["c"]["then"]["C"])),
        ("판정", lambda row: row["prov"]),
    ), write)


def section_d(rows, refs, write) -> None:
    write("## 5. D — F-147 (가설) · `%s` 의 모자란 쪽은 어디인가" % D_DOC)
    write("")
    for row in rows:
        if row["name"] != D_DOC:
            continue
        write("우리 %d · C 를 넣으면 %d · 기준 — %s" % (
            row["base"], row["var"]["C"], " · ".join(
                "%s %s" % (name, refs[name].get(row["path"], "-"))
                for name in REFS)))
        write("틈 전부 (P₀ 경계 사이 · 문서 차례) —")
        for line in row["lines"].get("D", ()):
            write(line)
    write("")


def section_e(rows, refs, write) -> None:
    write("## 6. E — `%s` · 캐시 없는 문서의 추정 높이" % E_DOC)
    write("")
    for row in rows:
        if row["name"] != E_DOC:
            continue
        write("우리 %d (%s) · 기준 — %s" % (
            row["base"], row["prov"], " · ".join(
                "%s %s" % (name, refs[name].get(row["path"], "-"))
                for name in REFS)))
        for line in row["lines"].get("E", ()):
            write(line)
    write("")
    write("### 같은 꼴의 규모 — 기본 문단 스타일의 `sz` 를 읽지 않는 문단")
    write("")
    write("글자 문단(표 안 포함) 가운데 기본 문단 스타일이 걸리고 런 · 스타일 사슬이 "
          "크기를 말하지 않아 추정기가 폴백(`body_size` · `docDefaults` · 20)으로 "
          "센 것. `작게` 는 기본 문단 스타일의 `sz` 가 폴백보다 큰 문단(우리 글자가 "
          "작다), `크게` 는 그 반대다.")
    write("")
    write("| 갈래 | 문단 | 문서 |")
    write("|---|---:|---:|")
    for key in ("글자 문단", "폴백", "작게", "크게", "같게", "선언 없음"):
        write("| %s | %d | %d |" % (
            {"폴백": "폴백으로 센 문단", "작게": "└ 작게",
             "크게": "└ 크게", "같게": "└ 같게 (폴백이 우연히 같다)",
             "선언 없음": "└ 기본 문단 스타일에 `sz` 선언이 없다"}.get(key,
                                                              key),
            sum(row["sz"]["count"][key] for row in rows),
            sum(1 for row in rows if row["sz"]["count"][key])))
    write("| 작게 또는 크게 | %d | %d |" % (
        sum(row["sz"]["count"]["작게"] + row["sz"]["count"]["크게"]
            for row in rows),
        sum(1 for row in rows if row["sz"]["count"]["작게"]
            or row["sz"]["count"]["크게"])))
    write("")


def section_overlap(rows, write) -> None:
    write("## 7. 원인이 겹치는 문서")
    write("")
    write("걸린다 = A 자리가 하나라도 있다 · B 가 뺄 캐시 경계가 하나라도 있다 · "
          "C 를 넣으면 경계가 달라진다 (각각 혼자 넣었을 때).")
    write("")
    sets = collections.Counter()
    for row in rows:
        hit = tuple(name for name, got in (
            ("A", any(item["kind"] == "자리" for item in row["a"]["found"])),
            ("B", bool(row["b"]["count"]["뺀 머리"]
                       + row["b"]["count"]["뺀 안"])),
            ("C", row["c"]["differs"])) if got)
        sets[hit] += 1
    write("| 걸리는 원인 | 문서 |")
    write("|---|---:|")
    for hit in sorted(sets, key=lambda hit: (len(hit), hit)):
        write("| %s | %d |" % (" + ".join(hit) or "없음", sets[hit]))
    write("| 둘 이상 | %d |" % sum(count for hit, count in sets.items()
                                if len(hit) >= 2))
    write("")


def section_docs(rows, refs, write) -> None:
    moved = [row for row in rows
             if any(row["var"][variant] != row["base"]
                    for variant in VARIANTS)]
    write("## 8. 고칠 안 가운데 하나라도 쪽 수를 바꾸는 문서 — 전부 (%d)"
          % len(moved))
    write("")
    write("| 문서 | 판정 | 우리 | %s | Pages | LibreOffice | Word 실측 |"
          % " | ".join(VARIANTS))
    write("|---|---|---:|%s---:|---:|---:|" % ("---:|" * len(VARIANTS)))
    for row in moved:
        write("| %s | %s | %d | %s | %s |" % (
            row["name"], row["prov"], row["base"],
            " | ".join(str(row["var"][variant]) for variant in VARIANTS),
            ref_cells(row, refs)))
    write("")


def write_tsv(name: str, rows, refs) -> None:
    """문서별 표 — 모든 문서. 탭으로 가른다."""
    head = ["문서", "판정", "우리", "Pages", "LibreOffice", "Word 실측", "A 자리",
            "B 뺀 캐시 경계", "C 한 쪽을 넘는 틈(가·나)"] + list(VARIANTS)
    lines = ["\t".join(head)]
    for row in rows:
        lines.append("\t".join(str(cell) for cell in (
            row["name"], row["prov"], row["base"],
            *(refs[ref].get(row["path"], "-") for ref in REFS),
            sum(1 for item in row["a"]["found"] if item["kind"] == "자리"),
            row["b"]["count"]["뺀 머리"] + row["b"]["count"]["뺀 안"],
            sum(1 for gap in row["c"]["gaps"]
                if gap[0] in ("가", "나") and gap[1] > 1),
            *(row["var"][variant] for variant in VARIANTS))))
    with open(name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def main() -> int:
    if not PATHS:
        raise SystemExit(USAGE)
    witness = Q.witnesses()
    order = sorted(PATHS, key=lambda path: Q._nfc(path).encode("utf-8"))
    rows = []
    for path in order:
        try:
            rows.append(study(path))
        except Mismatch as exc:
            raise SystemExit("자체 점검이 어긋났다: %s (문서 %s)"
                             % (exc, Q.short(path)))
        except Exception:
            sys.stderr.write("멈춤 — %s 에서 예외\n" % Q.short(path))
            raise

    refs = {name: {} for name in REFS}
    reasons = collections.Counter()
    for path in order:
        value, reason = Q.app_pages(path)
        reasons[reason] += 1
        if value is not None:
            refs["Pages"][path] = value
    notes = ["Pages — 값이 있는 문서 %d / %d (app 없음 %d · 원소 없음 %d · 읽을 수 "
             "없음 %d · 정수 아님 %d · 값이 0 인 문서 %d)"
             % (len(refs["Pages"]), len(order), reasons["app 없음"],
                reasons["원소 없음"], reasons["읽을 수 없음"],
                reasons["정수 아님"],
                sum(1 for value in refs["Pages"].values() if not value))]
    base = {row["path"]: row["base"] for row in rows}
    if OPTS["--lo"]:
        refs["LibreOffice"], told, total, lost = load_lo(OPTS["--lo"], order)
        notes.append("LibreOffice — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d · "
                     "표의 `ours` 열이 이 도구의 우리 쪽 수와 다른 줄 %d"
                     % (os.path.basename(OPTS["--lo"]), _digest(OPTS["--lo"]),
                        total, lost, sum(1 for path, value in told.items()
                                         if value != base[path])))
    if OPTS["--word"]:
        refs["Word 실측"], told, total, odd, lost = load_word(
            OPTS["--word"], order)
        notes.append("Word 실측 — 표 %s (지문 %s · 저장소 밖) · 줄 %d · 목록에 없는 "
                     "줄 %d · 정수가 아닌 줄 %d · 쓴 문서 %d · 표의 우리 쪽 열이 이 "
                     "도구와 다른 줄 %d · 표의 우리 쪽 = Pages 인 줄 %d"
                     % (os.path.basename(OPTS["--word"]),
                        _digest(OPTS["--word"]), total, lost, odd,
                        len(refs["Word 실측"]),
                        sum(1 for path, value in told.items()
                            if value != base[path]),
                        sum(1 for path, value in told.items()
                            if refs["Pages"].get(path) == value)))

    lines = []
    write = lines.append
    write("# Q-149 — 쪽 수가 틀리는 원인 넷의 규모와 고칠 안 A · B · C 의 양방향 "
          "효과 (측정 전용)")
    write("")
    write("03_src 묶음 해시 %s · 도구 05_external/tools/q149_causes.py "
          "(q140_jumps.py 를 불러 쓴다) · 문서 차례는 NFC 경로 차례" % Q.TREE)
    write("명령 (저장소 뿌리에서): python3 -I -B 05_external/tools/"
          "q149_causes.py --src <사본/03_src> -l <경로 목록> --lo "
          "05_external/results/Q149_lo_pages.tsv --word <Word 실측 표> --tsv "
          "05_external/results/Q149_docs.tsv")
    write("  사본 = `git archive a6a8e91 03_src` · 경로 목록 = `find "
          "05_external/data 00_test -name '*.docx' ! -name '~$*' | LC_ALL=C "
          "sort` 에서 `00_test/자동번호_시험문서.docx` 를 뺀 것")
    write("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 0 (실패하면 멈춘다)"
          % (len(PATHS), Q._print_of(PATHS), len(rows)))
    write("고칠 안 — 카드의 안: A · B · C · A+B+C · 곁 변형(도구 머리말): %s"
          % " · ".join(name for name in VARIANTS
                       if name not in ("A", "B", "C", "A+B+C")))
    write("자체 점검 (어긋나면 멈춘다 — 여기까지 왔으면 모두 맞았다) — ① ② ③ ⑤ "
          "문서 %d / %d (블록 %d · 문단 %d) · ② A 를 넣은 사본 %d 문서 · ④ 행으로 "
          "가른 표 %d (문서 %d) · ⑦ 캐시 없는 문서 %d"
          % (len(rows), len(order), sum(row["blocks"] for row in rows),
             sum(row["paras"] for row in rows),
             sum(1 for row in rows if any(row["a"]["p0"].values())),
             sum(row["c"]["split"] for row in rows),
             sum(1 for row in rows if row["c"]["split"]),
             sum(1 for row in rows if not row["cached"])))
    write("고칠 안을 넣은 출력의 가장 큰 쪽이 그 쪽 라벨의 끝과 다른 (문서, 안) %d"
          % sum(1 for row in rows for variant in VARIANTS
                if row["var"][variant] != row["ends"][variant]))
    for line in witness:
        write("⑥ " + line)
    for line in notes:
        write("기준 " + line)
    write("")
    section_refs(rows, refs, write)
    section_effect(rows, refs, write)
    section_a(rows, refs, write)
    section_b(rows, refs, write)
    section_c(rows, refs, write)
    section_d(rows, refs, write)
    section_e(rows, refs, write)
    section_overlap(rows, write)
    section_docs(rows, refs, write)
    if OPTS["--tsv"]:
        write_tsv(OPTS["--tsv"], rows, refs)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
