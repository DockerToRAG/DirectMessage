# -*- coding: utf-8 -*-
"""Q-170 — 쪽: 틈 추정의 여유를 문서에서 끌어내는 측정. 측정 전용 (F-146).

    python3 -I -B 05_external/tools/q170_margin.py --src <사본의 03_src> \\
        -l <경로 목록 파일> --lo <LibreOffice 쪽 수 표> \\
        --word <Word 실측 표> [--tsv <문서별 표를 쓸 자리>] > <결과 .txt>

제품 · 검사기 · 정답지 · 기록 문서를 바꾸지 않는다. 여유 규칙은 **이 도구 안의
메모리 계산**이다 — 제품이 낸 P₀ 경계에 이 도구가 추정 경계를 따로 더하고, 그
쪽 라벨로 제품의 M · E 를 다시 돌려 출력의 쪽 수를 읽는다. 결과는 표준출력에
쓰고 끝값은 0 이다. 끝값 1 은 아래 "스스로 멈춘다" 의 자리뿐이다.

## 원문 글자를 찍지 않는다

찍는 것은 경로 · 블록 경로 · 행 번호 · 쪽 수 · 높이 비 · 경계 수 · 판정뿐이다.
문서 이름은 `q140_jumps.short` 를 따른다(받은 코퍼스는 해시 앞 16 글자). 출력이
표지 밖에서 바뀐 줄은 **줄의 꼴**(목록 · 표 · 인용 · 제목 · 그 밖)과 수만 적는다.

## 사본을 읽는다 — 스스로 멈춘다

`q140_jumps.py` 를 불러 쓴다(고치지 않는다). 그 모듈이 `--src` 가 저장소 밖의
사본인지 · 묶음 해시가 맞는지 · `word2md` 가 사본에서 왔는지 확인한다. 묶음
해시는 **이 도구에 글자로 적은 기준**(`BASE_TREE`)과 견준다 — 다르면 멈춘다.
묶음 해시 · `word2md.__file__` · 사본의 자리는 표준오류로 찍고, 결과 파일에는
묶음 해시만 적는다. 변환이 실패한 문서가 있거나 아래 자체 점검이 하나라도
어긋나도 멈춘다.

`q149_causes.py` 는 불러 쓰지 못한다 — 그 도구는 기준 묶음 해시를 글자로 박아
두었고, 신호 복제에 그 뒤 제품에 들어온 F-144 의 접기(`pages._carried`)가 없다.
단위 · 채우기 · 틈 · 끼우기의 셈은 그 도구의 C 갈래를 따라 여기 다시 적었고,
신호 복제는 제품의 `_paragraphs` · `_carried` 를 그대로 불러 자리만 붙인다.

## 낱말 (`q149_causes.py` 의 C 갈래와 같다)

    캐시        `Paragraph.page_marks` 의 자리 하나 (`w:lastRenderedPageBreak`)
    경계        제품의 `Boundary`. 원천은 신호의 갈래(`schema` · `cached`)와
                `sources` 의 조각으로만 가른다 (D-88)
    캐시 경계   원천에 캐시가 든 경계 — 선언과 같은 자리여서 합쳐진 것도 든다
    단위        추정기가 높이를 쌓는 낱개 — 최상위 블록. 안에 캐시 경계가 있는
                최상위 표만 행으로 가른다. 행 높이는 제품 `table_height` 를 한
                행짜리 표에 부른 값이다. 캐시 묶음의 캐시가 모두 그 최상위 칸의
                첫 글자 앞이면 그 경계는 **행 머리**이고 아니면 행 안이다
    틈          이웃한 두 P₀ 경계(문서 처음 · 끝 포함) 사이의 단위들. 안에 P₀
                경계가 있는 단위는 어느 틈에도 들지 않는다 — 그 단위에서 경계
                앞뒤로 높이가 어떻게 갈리는지 모른다. 제품의 꼬리가 시작하는
                단위에서도 끊는다
    틈의 높이 r 단위 높이 ÷ 그 단위가 속한 절의 쪽 높이의 합 (쪽 · 분수로 센다)
    구역 (가)   마지막 캐시 경계 앞의 틈
         (나)   마지막 캐시 경계 뒤이지만 제품의 꼬리가 시작하기 전 — 같은 표의
                남은 행
         (다)   제품의 꼬리 (D-156 — 제품이 이미 추정한다)
    앞뒤가 캐시인 틈  틈 바로 앞의 P₀ 경계(첫 단위 머리의 것이거나 앞 단위 안의
                마지막 것)와 바로 뒤의 P₀ 경계가 모두 캐시 경계인 틈 — Word 가
                그 사이에 넘김을 적지 않은 자리다. 한 쪽 구간은 그 가운데 두 끝이
                모두 단위 머리인 것이다

## 한 쪽 구간 (카드 — 잴 것 1)

이웃한 두 **캐시 경계** 사이에 다른 경계가 없는 구간이다. 높이를 잴 수 있는
것은 **두 경계가 모두 단위의 머리**(블록 머리 · 가른 표의 행 머리)인 것뿐이다
— 그때 구간은 틈 하나와 같다(캐시 머리가 열고 캐시 머리가 닫는 틈). 한쪽이라도
단위 안(문단 가운데 · 행 가운데)이면 그 단위의 몫을 모르므로 재지 않고 따로
센다. 경계 열에서 센 "둘 다 단위 머리인 캐시–캐시 이웃 쌍" 의 수와 틈에서 고른
구간의 수가 같아야 한다(자체 점검 ⑥).

    R_max   그 문서의 한 쪽 구간 r 의 최대
    R_med   그 문서의 한 쪽 구간 r 의 중위 (구간 수가 짝수면 가운데 둘의 평균)

사분위는 선형 보간(가장 작은 값이 0 · 가장 큰 값이 1 인 자리)으로 센다.

## 갈래 — 이름 → 넣는 경계

    지금        제품 그대로 (넣지 않음)
    글자대로    Q-149 의 C — 제품의 꼬리 채우기를 문서 처음부터. 넘치는 단위는
                다음 쪽으로 밀고, 쪽 높이를 넘는 단위에는 단위 안 경계
    문턱 1      Q-149 의 `C 문턱 1` — 구역 (가) · (나) 의 틈마다 ⌈r − 1⌉ 개.
                (가) 에서 R_max 대신 한 쪽(1)을 둔 것과 같은 수다
    (가)        구역 (가) · (나) 의 틈마다 — r > R_max 이면 ⌈r / R_max⌉ − 1 개
    (나)        구역 (가) · (나) 의 틈마다 — (r / R_med 의 반올림) − 1 개
                (반올림은 반을 올린다 — ⌊x + 1/2⌋)
    (다)(가)    (가) 를 판정이 `cached_low` 인 문서에만
    (다)(나)    (나) 를 판정이 `cached_low` 인 문서에만
    (라)(가)    곁 갈래(카드 밖) — (가) 의 R_max 를 **끝 경계에 선언이 함께 없는**
    (라)(나)    한 쪽 구간에서만 끌어낸다. (나) 도 같다. 선언(쪽 · 절 나눔 ·
                `pageBreakBefore`)이 닫은 쪽은 쪽이 차기 전에 넘어갔을 수 있어
                한 쪽에 드는 높이를 말하지 않는다 — 그 쪽의 r 은 아래 한계일
                뿐이다. 그런 구간만 있는 문서에는 넣지 않는다

여유 규칙은 매개 변수가 없다 — 쓰는 값은 그 문서의 한 쪽 구간에서 끌어낸 R
뿐이다. 한 쪽 구간이 없는 문서에는 넣지 않는다(그 수를 까닭별로 적는다). 꼬리
(구역 다)는 모든 갈래에서 제품 그대로다. 한 쪽 구간 자신도 틈이므로 규칙이
그 안에 경계를 넣을 수 있다 — (가) 는 정의상 넣지 않고 (나) 는 r ≥ 1.5 R_med
인 구간에 넣는다. 그 수를 따로 적는다.

경계를 두는 자리 — 경계 k 개를 틈의 높이를 k + 1 개의 같은 몫으로 나누는
자리에 둔다. 틈의 누적 높이가 j 번째 몫의 끝을 넘는 단위의 머리에 두고, 그
단위가 틈의 첫 단위이거나 같은 단위에서 둘째부터면 단위 안에 둔다. 쪽 수는
경계 수만으로 정해지고 자리는 표지가 놓이는 블록만 바꾼다.

    표 안 / 밖  더한 경계가 표의 행 머리(첫 행 제외) · 행 안 · 통째 표의 안이면
                표 안, 그 밖(문단 · `Sdt` · 표 블록의 머리)은 표 밖

## 기준 셋

    Pages       원문 `docProps/app.xml` 의 `Pages` (`q140_jumps.app_pages` —
                제품을 쓰지 않는다). 낡은 값이 섞여 있다
    LibreOffice `--lo` 표의 `libreoffice` 열 (사용자가 따로 조판한 값). 표의
                `doc` 열은 파일 이름 앞 16 글자다
    Word 실측   `--word` 표의 여섯째 열 (이 맥의 Word 가 조판한 값). `#` 줄과
                머리 줄(첫 칸이 `묶음`)은 건너뛴다

우리 쪽 수는 출력 표지(`[Page_n]` · `[Page_a-b]`)가 보인 가장 큰 쪽이다. 갈래의
쪽 수도 바꾼 쪽 라벨로 **M · E 를 다시 돌린 출력**에서 읽는다.

양방향(AGENTS §6.6) — 갈래마다 기준과의 거리가 줄어든 문서 · 쪽 수가 그대로인
문서 · 쪽 수는 바뀌었는데 거리가 같은 문서 · 거리가 늘어난 문서와, 지금 기준과
맞는데 갈래가 깨는 문서를 같은 줄에 적는다. 0 이어도 칸을 비우지 않는다.

우리 쪽 수(출력 표지의 가장 큰 쪽)가 P₁ 의 쪽 수(`verdict.pages`)와 다른 문서는
멈추지 않고 머리에 센다 — 쪽을 여는 블록이 표지를 내지 못하는 자리(F-66 ·
D-160 — 목록 가운데서 열린 쪽)가 있으면 마지막 쪽의 표지가 없을 수 있다.

## 자체 점검 (머리에 수를 적는다 — 하나라도 어긋나면 멈춘다)

    ① 이 도구의 사슬 출력 = 제품 `convert`
    ② 자리를 붙인 신호 복제에서 자리를 뗀 값 = 제품 `pages._signals`
    ③ 행으로 가르지 않은 단위로 꼬리만 채워 끼운 (쪽 라벨, 경계) = 제품
       `pages1` · `bounds1`
    ④ 행 높이의 합 = 제품의 표 높이, 단위 높이의 합 = 제품 `heights`
    ⑤ 행으로 가른 단위로 꼬리만 채워 끼운 (쪽 라벨, 경계) = 제품 — **넣지 않은
       값 = 지금 제품**. 넣을 경계가 없는 갈래는 이 값을 쓴다
    ⑥ 경계 열에서 센 잴 수 있는 캐시–캐시 이웃 쌍 = 틈에서 고른 한 쪽 구간
    ⑦ `q140_jumps` 의 증인 셋
"""

from __future__ import annotations

import bisect
import collections
import dataclasses
import difflib
import fractions
import hashlib
import importlib.util
import math
import os
import re
import sys
from typing import Dict, List, Optional

# 카드가 정한 기준 제품 — `git rev-parse fc94fb3:03_src`
BASE_TREE = "b4748e14899b4162e1d9f5e54fead18675285fb7"
USAGE = ("사용법: q170_margin.py --src <사본의 03_src> [-l <경로 목록 파일>]... "
         "[--lo <표>] [--word <표>] [--tsv <자리>] [<.docx 경로>]...")

Fraction = fractions.Fraction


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

import word2md                                               # noqa: E402
from word2md import emit, ir0, materialize, parse            # noqa: E402
from word2md.__main__ import convert                         # noqa: E402
from word2md.dla import heights, pages                       # noqa: E402
from word2md.dla import walk as dla_walk                     # noqa: E402

REFS = ("Pages", "LibreOffice", "Word 실측")
PROVENANCES = ("cached", "cached_low", "estimated")
# 갈래 — 이름 → (넣는 길, `cached_low` 문서에만인가). 머리말 "갈래"
VARIANTS = collections.OrderedDict((
    ("지금", ("now", False)),
    ("글자대로", ("fill", False)),
    ("문턱 1", ("one", False)),
    ("(가)", ("max", False)),
    ("(나)", ("med", False)),
    ("(다)(가)", ("max", True)),
    ("(다)(나)", ("med", True)),
    ("(라)(가)", ("max_nat", False)),
    ("(라)(나)", ("med_nat", False)),
))
RULES = ("(가)", "(나)", "(다)(가)", "(다)(나)", "(라)(가)", "(라)(나)")
# 높이 갈래 — (이름, 아래, 위). 아래 < r ≤ 위 (`q149_causes.py` 와 같은 끝)
STEPS = (("1 ~ 1.25쪽", 1, 1.25), ("1.25 ~ 1.5쪽", 1.25, 1.5),
         ("1.5 ~ 2쪽", 1.5, 2), ("2 ~ 3쪽", 2, 3),
         ("3쪽 넘음", 3, float("inf")))
SPREAD = (("0.5 이하", -1, 0.5), ("0.5 ~ 0.75", 0.5, 0.75),
          ("0.75 ~ 1", 0.75, 1)) + STEPS
SINGLE = re.compile(r"^\[Page_(\d+)\]$")
RANGE = re.compile(r"^\[Page_(\d+)-(\d+)\]$")


class Mismatch(Exception):
    """자체 점검이 어긋났다."""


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

    문단 차례 · 자리 글자 · 이어 적은 행(F-144)은 제품의 `_paragraphs` ·
    `_carried` 를 그대로 부른다. 덧붙인 것은 `row`(최상위 표의 행)와
    `first` 뿐이다. 표 블록의 `first` 는 그 **최상위 칸**에서 캐시 앞에 글자가
    없다는 뜻이고, 같은 (행, 순서) 묶음의 캐시가 하나라도 글자 뒤면 거짓이다.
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
        found = list(pages._paragraphs(block))
        carried = pages._carried(found)
        for para, at_row, at_cell, seat in found:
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
                    if order == 0 and seat[:2] in carried:
                        continue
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


# ── 단위 · 채우기 · 틈 ────────────────────────────────────────────────────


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
    decl_head: bool = False   # 그 머리 경계에 선언이 실렸다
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
        declared = any(e.source == "schema" for e in head[index])
        inner_cache = sum(1 for e in body[index] if e.source == "cached")
        inner_decl = len(body[index]) - inner_cache
        if not (rows and is_table and inner_cache):
            out.append(Unit(index, None, tall[index], frame.height, is_table,
                            opened, cached, declared, inner_cache,
                            inner_decl))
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
        out[first].decl_head = declared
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

    제품과 다른 줄은 `unit.cache` 를 보는 둘뿐이다 — 안에 캐시 경계가 있는
    단위는 밀지 않고 높이를 쌓지 않으며 그 뒤 누적을 0 으로 둔다. 꼬리에는
    그런 단위가 없으므로 꼬리에서만 돌리면 제품과 같다 (자체 점검 ③ ⑤).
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
    """문턱을 둔 틈 추정 — `q149_causes.py` 의 같은 이름 함수와 같은 셈.

    구역 (가) · (나) 의 틈에서 누적 높이(쪽)가 `margin`, `margin + 1`, … 을
    넘을 때마다 경계 하나 — 높이가 h 인 틈에 ⌈h − margin⌉ 개다. 꼬리는 제품의
    채우기 그대로다.
    """
    extra = []
    total = Fraction(0)
    count = 0
    fresh = True
    for at in range(tail_at):
        unit = units[at]
        if unit.cache or unit.decl:
            total, count, fresh = Fraction(0), 0, True
            continue
        if unit.head:
            total, count, fresh = Fraction(0), 0, True
        total += Fraction(unit.height, unit.limit)
        first = not fresh
        while total > margin + count:
            extra.append((at, first, "gap %.2f>%.2f" % (total,
                                                        margin + count)))
            count += 1
            first = False
        fresh = False
    return extra + fill(units, tail_at)


def place(units, gap, count: int):
    """틈 하나에 경계 `count` 개 — 높이를 같은 몫으로 나누는 자리 (머리말)."""
    out = []
    if count <= 0:
        return out
    share = gap["height"] / (count + 1)
    total = Fraction(0)
    nth = 1
    for at in range(gap["first"], gap["last"] + 1):
        unit = units[at]
        total += Fraction(unit.height, unit.limit)
        fresh = True
        while nth <= count and total > share * nth:
            out.append((at, fresh and at != gap["first"],
                        "gap %d/%d" % (nth, count + 1)))
            fresh = False
            nth += 1
    return out


def rule_count(kind: str, height: Fraction, ratio: Fraction) -> int:
    """규칙이 높이 `height` 인 틈에 넣는 경계 수 — `ratio` 는 R_max · R_med."""
    if kind.startswith("max"):
        return math.ceil(height / ratio) - 1 if height > ratio else 0
    return max(math.floor(height / ratio + Fraction(1, 2)) - 1, 0)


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


def gaps_of(units, tail_at: int):
    """틈 열 — 첫 단위 · 끝 단위 · 높이(쪽) · 구역 · 연 것 · 닫은 것.

    연 것은 첫 단위 머리 경계의 갈래(`캐시` — 선언이 함께여도 · `선언`)이거나
    `문서 처음` · `꼬리 시작` · `단위 안 경계`(바로 앞 단위 안의 경계)다. 닫은
    것은 끝 단위 다음 단위의 머리 경계 갈래(`캐시` · `선언`)이거나 `단위 안
    경계`(다음 단위가 안에 경계를 가진다) · `꼬리 시작` · `문서 끝` 이다.
    """
    last_cache = max((at for at, unit in enumerate(units)
                      if unit.cache or unit.cached_head), default=-1)
    out = []
    current = None
    for at, unit in enumerate(units):
        if unit.cache or unit.decl:
            current = None
            continue
        if unit.head or current is None or at == tail_at:
            region = ("다" if at >= tail_at else
                      "나" if at >= last_cache else "가")
            start = ("캐시" if unit.cached_head else
                     "선언" if unit.head else
                     "문서 처음" if at == 0 else
                     "꼬리 시작" if at == tail_at else "단위 안 경계")
            current = dict(first=at, last=at, height=Fraction(0),
                           region=region, start=start)
            out.append(current)
        current["last"] = at
        current["height"] += Fraction(unit.height, unit.limit)
    for gap in out:
        nxt = gap["last"] + 1
        if nxt >= len(units):
            close = "문서 끝"
        elif units[nxt].head:
            close = "캐시" if units[nxt].cached_head else "선언"
        elif units[nxt].cache or units[nxt].decl:
            close = "단위 안 경계"
        else:
            close = "꼬리 시작"
        gap["close"] = close
        gap["close_decl"] = (close == "캐시" and units[nxt].decl_head)
        gap["one"] = gap["start"] == "캐시" and close == "캐시"
        members = units[gap["first"]:gap["last"] + 1]
        gap["rows"] = sum(1 for unit in members if unit.row is not None)
        gap["tables"] = sum(1 for unit in members
                            if unit.table and unit.row is None)
        gap["units"] = len(members)
    return out


def boundary_seq(doc, head, body, units):
    """P₀ 경계 열 — (단위 차례, 단위 머리인가, 캐시가 실렸나) 를 문서 차례로.

    머리 신호는 경계 하나다. 가른 표의 안쪽 캐시 경계는 `first` 면 그 행의
    머리다. 단위 차례는 줄지 않는다.
    """
    first_unit = {}
    split = set()
    for at, unit in enumerate(units):
        first_unit.setdefault(unit.block, at)
        if unit.row is not None:
            split.add(unit.block)
    seq = []
    for index in range(len(doc.body)):
        base = first_unit[index]
        if head[index]:
            seq.append((base, True, any(e.source == "cached"
                                        for e in head[index])))
        for entry in body[index]:
            if index in split:
                seq.append((base + entry.row, entry.source == "cached"
                            and entry.first, entry.source == "cached"))
            else:
                seq.append((base, False, entry.source == "cached"))
    return seq


def cache_pairs(seq):
    """경계 열의 캐시–캐시 이웃 쌍 — (잴 수 있는 것, 단위 안 끝, 같은 단위).

    잴 수 있는 쌍은 두 경계가 모두 단위 머리이고 단위가 다른 것이다.
    """
    clean = partial = same = 0
    for one, two in zip(seq, seq[1:]):
        if not (one[2] and two[2]):
            continue
        if not (one[1] and two[1]):
            partial += 1
        elif one[0] == two[0]:
            same += 1
        else:
            clean += 1
    return clean, partial, same


# ── 통계 ─────────────────────────────────────────────────────────────────


def median(values):
    ordered = sorted(values)
    size = len(ordered)
    mid = size // 2
    if size % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def quantile(ordered, share: Fraction):
    """선형 보간 사분위 — 가장 작은 값이 0 · 가장 큰 값이 1 인 자리."""
    spot = (len(ordered) - 1) * share
    low = math.floor(spot)
    if low + 1 >= len(ordered):
        return ordered[low]
    return ordered[low] + (spot - low) * (ordered[low + 1] - ordered[low])


def five(values) -> str:
    """최소 · 사분위 1 · 중위 · 사분위 3 · 최대."""
    if not values:
        return "값 없음"
    ordered = sorted(values)
    return "최소 %.3f · 사분위1 %.3f · 중위 %.3f · 사분위3 %.3f · 최대 %.3f" % (
        float(ordered[0]), float(quantile(ordered, Fraction(1, 4))),
        float(median(ordered)), float(quantile(ordered, Fraction(3, 4))),
        float(ordered[-1]))


def spread(values, steps=SPREAD) -> str:
    return " · ".join("%s %d" % (label, sum(1 for v in values
                                             if low < v <= high))
                      for label, low, high in steps)


# ── 출력 ─────────────────────────────────────────────────────────────────


def top_page(markdown: str) -> int:
    """출력 표지(두 꼴)가 보인 가장 큰 쪽 — 표지가 없으면 1."""
    marks, _ = Q.markers(markdown)
    return max((last for _, last, _ in marks), default=1)


def emitted(doc, labels, labels1, read) -> str:
    """바꾼 쪽 라벨로 M · E 를 다시 돌린 출력."""
    result = materialize.apply(labels.refined, labels.tables,
                               dla_walk.tables(doc), pages=labels1)
    return emit.render(doc, labels, result, prefix="media",
                       read=read).markdown


def _shape(line: str) -> str:
    """줄의 꼴 — 원문 글자를 찍지 않으려고 꼴만 적는다."""
    text = line.lstrip()
    if re.match(r"([-*+]|\d+[.)])\s", text):
        return "목록"
    if text.startswith("|"):
        return "표"
    if text.startswith(">"):
        return "인용"
    if text.startswith("#"):
        return "제목"
    return "그 밖"


def off_marker(before: str, after: str):
    """표지 줄을 뺀 두 출력의 차이 — (갈래, {줄 꼴: 바뀐 줄 수}).

    표지 줄(두 꼴)을 빼고, 이어진 빈 줄을 하나로 접고, 앞뒤 빈 줄을 뗀 뒤
    견준다 — 표지는 앞뒤에 빈 줄을 두고 나가므로 표지와 함께 오간 빈 줄은
    차이가 아니다. 갈래는 `같음`(표지 밖이 같다) · `빈 줄`(빈 줄의 자리만
    다르다 — 예: 목록이 표지에서 끊겼다) · `줄`(그 밖의 줄도 다르다)이다.
    바뀐 줄은 지운 줄과 더한 줄을 함께 센다.
    """
    def keep(text):
        out = []
        for line in text.split("\n"):
            if SINGLE.match(line) or RANGE.match(line):
                continue
            if not line.strip() and (not out or not out[-1].strip()):
                continue
            out.append(line)
        while out and not out[-1].strip():
            out.pop()
        return out
    one, two = keep(before), keep(after)
    if one == two:
        return "같음", {}
    if [x for x in one if x.strip()] == [x for x in two if x.strip()]:
        return "빈 줄", {}
    shapes = collections.Counter()
    matcher = difflib.SequenceMatcher(None, one, two, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        for line in one[i1:i2] + two[j1:j2]:
            if line.strip():
                shapes[_shape(line)] += 1
    return "줄", dict(shapes)


# ── 한 문서 ──────────────────────────────────────────────────────────────


def check(ok: bool, name: str, path: str) -> None:
    if not ok:
        raise Mismatch("%s — %s" % (name, Q.short(path)))


def where_of(units, at: int, is_head: bool) -> str:
    """더한 경계의 자리 — 표 안 / 표 밖 (머리말)."""
    unit = units[at]
    if unit.table and not (is_head and not unit.row):
        return "표 안"
    return "표 밖"


def study(path: str):
    """한 문서의 셈. 원문 글자를 담지 않는다."""
    doc = parse.parse(path)

    def read(target, src=path):
        return parse.part(src, target)

    labels, markdown = Q.chain(doc, read)
    told = labels.verdict
    base = top_page(markdown)
    check(convert(path)[0] == markdown, "① convert", path)
    head, body = signals(doc)
    check((plain(head), plain(body)) == pages._signals(doc), "② 신호", path)
    scale = heights.Scale(stat=labels.stats, default_size=doc.default_size)
    tall = heights.heights(doc, scale)
    box = heights.frames(doc)
    decl = heights.declarations(doc)
    ok = usable(box)
    bounds0 = labels.bounds0
    tail = pages._tail_start(bounds0)
    flat = units_of(doc, head, body, tall, box, scale, decl, rows=False)
    flat_at = next((at for at, unit in enumerate(flat) if unit.block >= tail),
                   len(flat))
    now = (labels.pages1, labels.bounds1)
    check(assemble(doc, bounds0, body, flat,
                   fill(flat, flat_at) if ok else []) == now, "③ P₁", path)
    units = units_of(doc, head, body, tall, box, scale, decl, rows=True)
    tail_at = next((at for at, unit in enumerate(units)
                    if unit.block >= tail), len(units))
    tail_fill = fill(units, tail_at) if ok else []
    check(assemble(doc, bounds0, body, units, tail_fill) == now,
          "⑤ 넣지 않은 값", path)
    cached = pages._has_cache(bounds0)
    gaps = gaps_of(units, tail_at)
    ones = [gap for gap in gaps if gap["one"]]
    seq = boundary_seq(doc, head, body, units)
    clean, partial, same = cache_pairs(seq)
    check(clean == len(ones), "⑥ 한 쪽 구간의 수", path)
    keys = [item[0] for item in seq]
    owner = {}
    for number, gap in enumerate(gaps):
        before = bisect.bisect_right(keys, gap["first"]) - 1
        after = bisect.bisect_right(keys, gap["last"])
        gap["caches"] = (before >= 0 and seq[before][2]
                         and after < len(seq) and seq[after][2])
        for at in range(gap["first"], gap["last"] + 1):
            owner[at] = number
    ratios = [gap["height"] for gap in ones]
    natural = [gap["height"] for gap in ones if not gap["close_decl"]]
    told_r = {"max": max(ratios) if ratios else None,
              "med": median(ratios) if ratios else None,
              "max_nat": max(natural) if natural else None,
              "med_nat": median(natural) if natural else None}
    cache_bounds = sum(1 for bound in bounds0 if pages._is_cache(bound))

    def extra_of(kind: str, only_low: bool):
        """갈래 하나의 (추정 경계 열, 틈마다 넣은 수)."""
        if not ok or kind == "now":
            return tail_fill, {}
        if kind == "fill":
            return fill(units, 0), {}
        if kind == "one":
            return fill_margin(units, tail_at, Fraction(1)), {}
        if only_low and told.provenance != "cached_low":
            return tail_fill, {}
        ratio = told_r[kind]
        if ratio is None or ratio <= 0:
            return tail_fill, {}
        out, counts = [], {}
        for number, gap in enumerate(gaps):
            if gap["region"] not in ("가", "나"):
                continue
            count = rule_count(kind, gap["height"], ratio)
            if count:
                counts[number] = count
                out.extend(place(units, gap, count))
        return out + tail_fill, counts

    done = {}
    got = {}
    for name, (kind, only_low) in VARIANTS.items():
        extra, counts = extra_of(kind, only_low)
        key = tuple(extra)
        if key not in done:
            if key == tuple(tail_fill):
                labels1 = now[0]
                text = markdown
            else:
                labels1 = assemble(doc, bounds0, body, units, extra)[0]
                text = (markdown if labels1 == labels.pages1
                        else emitted(doc, labels, labels1, read))
            done[key] = dict(
                pages=top_page(text),
                ends=max((mark.span[1] for mark in labels1), default=1),
                changed=text != markdown,
                outside=(("같음", {}) if text == markdown
                         else off_marker(markdown, text)))
        item = dict(done[key])
        outer = [(at, is_head) for at, is_head, _ in extra if at < tail_at]
        item["counts"] = counts
        item["added"] = len(outer)
        item["tail"] = len(extra) - len(outer)
        item["where"] = collections.Counter(
            where_of(units, at, is_head) for at, is_head in outer)
        item["caches"] = sum(1 for at, _ in outer if at in owner
                             and gaps[owner[at]]["caches"])
        item["no_gap"] = sum(1 for at, _ in outer if at not in owner)
        got[name] = item

    return dict(
        path=path, name=Q.short(path), base=base, prov=told.provenance,
        p1=told.pages,
        geometry=ok, cached=cached, cache_bounds=cache_bounds,
        blocks=len(doc.body),
        split=len({unit.block for unit in units if unit.row is not None}),
        gaps=[dict(region=gap["region"], height=gap["height"],
                   one=gap["one"], close_decl=gap["close_decl"],
                   caches=gap["caches"],
                   rows=gap["rows"], tables=gap["tables"],
                   units=gap["units"], start=gap["start"],
                   close=gap["close"])
              for gap in gaps],
        pairs=(clean, partial, same), r_max=told_r["max"],
        r_med=told_r["med"], r_max_nat=told_r["max_nat"],
        r_med_nat=told_r["med_nat"],
        var={name: item["pages"] for name, item in got.items()},
        got=got)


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
    `#` 로 시작하는 줄과 첫 칸이 `묶음` 인 머리 줄은 건너뛴다.
    """
    known = {Q._nfc(path): path for path in paths}
    out, told = {}, {}
    total = odd = lost = 0
    with open(name, encoding="utf-8") as handle:
        for line in handle:
            if not line.strip() or line.startswith("#"):
                continue
            cells = line.rstrip("\n").split("\t")
            if cells[0] == "묶음":
                continue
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
    """갈래 하나가 한 문서를 기준에 대해 어느 쪽으로 옮겼는가."""
    was, now = abs(before - ref), abs(after - ref)
    if now < was:
        return "가까워짐"
    if now > was:
        return "멀어짐"
    return "그대로" if after == before else "거리 같음"


# ── 글로 적기 ────────────────────────────────────────────────────────────


def tally(rows, ref, variant: str):
    """양방향 셈 — (문서, 방향 셈, 맞음 앞, 맞음 뒤, 깨짐, ±1 앞, ±1 뒤,
    차이 합 앞, 차이 합 뒤). 차이 합 뒤 = 앞 − 줄어든 거리 + 늘어난 거리다
    (`shift`)."""
    part = [(row["base"], row["var"][variant], ref[row["path"]])
            for row in rows if row["path"] in ref]
    moves = collections.Counter(direction(*item) for item in part)
    return (len(part), moves,
            sum(1 for b, _, r in part if b == r),
            sum(1 for _, v, r in part if v == r),
            sum(1 for b, v, r in part if b == r and v != r),
            sum(1 for b, _, r in part if abs(b - r) <= 1),
            sum(1 for _, v, r in part if abs(v - r) <= 1),
            sum(abs(b - r) for b, _, r in part),
            sum(abs(v - r) for _, v, r in part))


def shift(rows, ref, variant: str):
    """문서마다 거리의 변화 — [(늘어난 거리 − 줄어든 거리, 문서 이름)]."""
    return [(abs(row["var"][variant] - ref[row["path"]])
             - abs(row["base"] - ref[row["path"]]), row["name"])
            for row in rows if row["path"] in ref]


def tally_line(rows, ref, variant: str) -> str:
    size, moves, hit0, hit1, broke, near0, near1, sum0, sum1 = tally(
        rows, ref, variant)
    moved = shift(rows, ref, variant)
    return ("%d | %d | %d | %d | %d | %d → %d | %d | %d → %d | %d → %d | "
            "%d / %d"
            % (size, moves["가까워짐"], moves["그대로"], moves["거리 같음"],
               moves["멀어짐"], hit0, hit1, broke, near0, near1, sum0, sum1,
               -sum(d for d, _ in moved if d < 0),
               sum(d for d, _ in moved if d > 0)))


TALLY_HEAD = ("| 문서 | 가까워짐 | 그대로 | 거리 같음 | 멀어짐 | 맞음 앞 → 뒤 | "
              "지금 맞는데 깨짐 | ±1 안 앞 → 뒤 | 차이 절댓값 합 앞 → 뒤 | "
              "줄어든 거리 / 늘어난 거리 |")
TALLY_RULE = "|---:|---:|---:|---:|---:|---|---:|---|---|---|"


def section_head(rows, refs, write) -> None:
    write("## 0. 지금 — 기준마다 우리 쪽 수와의 차이")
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


def section_one(rows, write) -> None:
    cached = [row for row in rows if row["cached"]]
    write("## 1. 지금 추정기로 — 한 쪽 구간의 높이 비 r · 한 쪽을 넘는 틈")
    write("")
    write("캐시 문서(경계 어디든 캐시 · `pages._has_cache`) %d / %d · 그 가운데 "
          "쪽 기하를 쓸 수 없어 추정하지 않는 문서 %d · 판정 %s"
          % (len(cached), len(rows),
             sum(1 for row in cached if not row["geometry"]),
             " · ".join("%s %d" % (prov, sum(1 for row in cached
                                              if row["prov"] == prov))
                        for prov in PROVENANCES)))
    write("행으로 가른 최상위 표 %d (문서 %d)"
          % (sum(row["split"] for row in cached),
             sum(1 for row in cached if row["split"])))
    clean = sum(row["pairs"][0] for row in cached)
    partial = sum(row["pairs"][1] for row in cached)
    same = sum(row["pairs"][2] for row in cached)
    write("")
    write("### 1-1. 캐시–캐시 이웃 쌍 (경계 열에서 · 사이에 다른 경계 없음)")
    write("")
    write("| 갈래 | 쌍 | 문서 |")
    write("|---|---:|---:|")
    write("| 잴 수 있음 — 두 경계가 모두 단위 머리 (= 한 쪽 구간) | %d | %d |"
          % (clean, sum(1 for row in cached if row["pairs"][0])))
    write("| 재지 않음 — 한쪽이라도 단위 안(문단 · 행 가운데) | %d | %d |"
          % (partial, sum(1 for row in cached if row["pairs"][1])))
    write("| 재지 않음 — 같은 단위 머리에 두 경계 | %d | %d |"
          % (same, sum(1 for row in cached if row["pairs"][2])))
    write("")
    none = [row for row in cached if not row["pairs"][0]]
    write("한 쪽 구간이 없는 캐시 문서 %d — 캐시 경계 하나 이하 %d · 둘 "
          "이상인데 잴 수 있는 쌍이 없음 %d (여유 규칙이 넣지 않는다)"
          % (len(none), sum(1 for row in none if row["cache_bounds"] <= 1),
             sum(1 for row in none if row["cache_bounds"] >= 2)))
    write("")
    write("### 1-2. 한 쪽 구간의 r 분포")
    write("")
    ones = [(row, gap) for row in cached for gap in row["gaps"]
            if gap["one"]]
    write("| 묶음 | 구간 | 문서 | r 의 다섯 값 |")
    write("|---|---:|---:|---|")
    for label, keep in (
            ("전부", lambda row, gap: True),
            ("판정 cached", lambda row, gap: row["prov"] == "cached"),
            ("판정 cached_low", lambda row, gap: row["prov"] == "cached_low"),
            ("끝 경계에 선언이 함께 없음 (캐시만으로 닫힘)",
             lambda row, gap: not gap["close_decl"]),
            ("끝 경계에 선언이 함께", lambda row, gap: gap["close_decl"]),
            ("표가 없는 구간 (행 · 통째 표 0)",
             lambda row, gap: not gap["rows"] and not gap["tables"]),
            ("가른 표의 행만",
             lambda row, gap: gap["rows"] == gap["units"]),
            ("그 밖 (통째 표를 품거나 행과 다른 단위가 섞임)",
             lambda row, gap: (gap["rows"] or gap["tables"])
             and gap["rows"] != gap["units"])):
        part = [(row, gap) for row, gap in ones if keep(row, gap)]
        write("| %s | %d | %d | %s |" % (
            label, len(part), len({row["path"] for row, _ in part}),
            five([gap["height"] for _, gap in part])))
    write("")
    write("r 의 높이 갈래 (전부 %d) — %s"
          % (len(ones), spread([gap["height"] for _, gap in ones])))
    write("")
    for key, label in (("", "한 쪽 구간"),
                       ("_nat", "끝 경계에 선언이 함께 없는 한 쪽 구간 ((라))")):
        have = [row for row in cached if row["r_max" + key] is not None]
        write("문서마다의 R — %s이 있는 문서 %d" % (label, len(have)))
        write("  R_max: %s" % five([row["r_max" + key] for row in have]))
        write("  R_med: %s" % five([row["r_med" + key] for row in have]))
        write("  R_max 의 높이 갈래 — %s"
              % spread([row["r_max" + key] for row in have]))
        write("  R_med 의 높이 갈래 — %s"
              % spread([row["r_med" + key] for row in have]))
    have = [row for row in cached if row["r_max"] is not None]
    write("한 쪽 구간 수가 1 인 문서 %d (R_max = R_med)"
          % sum(1 for row in have
                if sum(1 for gap in row["gaps"] if gap["one"]) == 1))
    write("")
    write("### 1-3. 한 쪽을 넘는 틈 — 구역 (가) · (나)")
    write("")
    wide = [(row, gap) for row in cached for gap in row["gaps"]
            if gap["region"] in ("가", "나") and gap["height"] > 1]
    write("| 구역 | 틈 | 문서 | 한 쪽을 넘는 틈 | 문서 | 그 가운데 한 쪽 구간 |")
    write("|---|---:|---:|---:|---:|---:|")
    for key, label in (("가", "(가) 마지막 캐시 앞"),
                       ("나", "(나) 마지막 캐시 뒤 · 꼬리 앞 (같은 표 안)"),
                       ("다", "(다) 제품의 꼬리")):
        part = [(row, gap) for row in cached for gap in row["gaps"]
                if gap["region"] == key]
        over = [(row, gap) for row, gap in part if gap["height"] > 1]
        write("| %s | %d | %d | %d | %d | %d |" % (
            label, len(part), len({row["path"] for row, _ in part}),
            len(over), len({row["path"] for row, _ in over}),
            sum(1 for _, gap in over if gap["one"])))
    write("")
    write("한 쪽을 넘는 틈의 높이 분포 — (가) · (나) %d: %s"
          % (len(wide), spread([gap["height"] for _, gap in wide], STEPS)))
    write("그 가운데 한 쪽 구간(캐시 머리가 열고 캐시 머리가 닫음) %d: %s"
          % (sum(1 for _, gap in wide if gap["one"]),
             spread([gap["height"] for _, gap in wide if gap["one"]], STEPS)))
    write("그 가운데 앞뒤 경계가 모두 캐시 경계인 틈 %d (한 쪽 구간 %d · 한쪽 끝이 "
          "단위 안 %d) · 그 밖 %d — 앞뒤가 캐시면 Word 는 그 사이에 넘김을 적지 "
          "않았다: %s"
          % (sum(1 for _, gap in wide if gap["caches"]),
             sum(1 for _, gap in wide if gap["one"]),
             sum(1 for _, gap in wide if gap["caches"] and not gap["one"]),
             sum(1 for _, gap in wide if not gap["caches"]),
             spread([gap["height"] for _, gap in wide if gap["caches"]],
                    STEPS)))
    write("틈을 연 것 × 닫은 것 (한 쪽을 넘는 틈) — %s" % " · ".join(
        "%s→%s %d" % (start, close, count) for (start, close), count in
        sorted(collections.Counter((gap["start"], gap["close"])
                                   for _, gap in wide).items())))
    write("")


def section_rules(rows, refs, write) -> None:
    write("## 2. 여유 규칙 — 넣는 경계 · 쪽 수가 바뀌는 문서")
    write("")
    cached = [row for row in rows if row["cached"]]
    write("| 갈래 | 꼬리 앞에 넣은 경계 | 표 안 | 표 밖 | 앞뒤가 캐시인 틈에 | 틈 "
          "밖 단위에 | 꼬리의 추정 경계 | 경계를 넣은 틈 | 그 가운데 한 쪽 구간 | "
          "쪽 수가 바뀐 문서 | 그 쪽 수 합 앞 → 뒤 |")
    write("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|")
    for name in VARIANTS:
        moved = [row for row in rows if row["var"][name] != row["base"]]
        added = sum(row["got"][name]["added"] for row in rows)
        inside = sum(row["got"][name]["where"]["표 안"] for row in rows)
        outside = sum(row["got"][name]["where"]["표 밖"] for row in rows)
        gaps = sum(len(row["got"][name]["counts"]) for row in rows)
        ones = sum(1 for row in rows
                   for number in row["got"][name]["counts"]
                   if row["gaps"][number]["one"])
        cells = (name, added, inside, outside,
                 sum(row["got"][name]["caches"] for row in rows),
                 sum(row["got"][name]["no_gap"] for row in rows),
                 sum(row["got"][name]["tail"] for row in rows),
                 gaps if name in RULES else "-",
                 ones if name in RULES else "-", len(moved),
                 "%d → %d" % (sum(row["base"] for row in moved),
                              sum(row["var"][name] for row in moved)))
        write("| %s |" % " | ".join(str(cell) for cell in cells))
    write("")
    write("`꼬리 앞에 넣은 경계` 는 제품의 꼬리가 시작하는 단위 앞(구역 가 · 나)에 "
          "둔 추정 경계다 — 제품은 0 이다. `꼬리의 추정 경계` 는 꼬리(구역 다)의 "
          "것이고 제품과 같아야 한다 — 글자대로만 꼬리 채우기의 누적이 문서 처음부터 "
          "이어져 달라질 수 있다. `앞뒤가 캐시인 틈에` 는 꼬리 앞에 넣은 경계 가운데 "
          "앞뒤 P₀ 경계가 모두 캐시 경계인 틈 안의 것, `틈 밖 단위에` 는 안에 P₀ "
          "경계가 있어 어느 틈에도 들지 않는 단위에 둔 것(글자대로가 민 머리 경계)이다. "
          "`경계를 넣은 틈` · `한 쪽 구간` 은 규칙 갈래만 센다. 행은 모든 문서(%d)를 "
          "센다." % len(rows))
    write("")
    write("규칙이 넣지 않는 캐시 문서 — 한 쪽 구간 없음 %d · R 이 0 %d · "
          "(라) 에서 끝 경계에 선언이 함께 없는 구간이 없음 %d · (다) 에서 판정이 "
          "cached_low 가 아님 %d"
          % (sum(1 for row in cached if row["r_max"] is None),
             sum(1 for row in cached
                 if row["r_max"] is not None and row["r_max"] <= 0),
             sum(1 for row in cached if row["r_max_nat"] is None),
             sum(1 for row in cached if row["prov"] != "cached_low")))
    write("")
    write("### 2-1. 표지 밖 출력")
    write("")
    write("| 갈래 | 출력이 바뀐 문서 | 표지 줄뿐 | 표지 + 빈 줄 | 그 밖의 줄도 | 그 밖 "
          "줄의 꼴 (지운 줄 + 더한 줄) |")
    write("|---|---:|---:|---:|---:|---|")
    for name in VARIANTS:
        if name == "지금":
            continue
        kinds = collections.Counter()
        shapes = collections.Counter()
        changed = 0
        for row in rows:
            item = row["got"][name]
            if not item["changed"]:
                continue
            kind, shape = item["outside"]
            kinds[kind] += 1
            shapes.update(shape)
            changed += 1
        write("| %s | %d | %d | %d | %d | %s |" % (
            name, changed, kinds["같음"], kinds["빈 줄"], kinds["줄"],
            " · ".join("%s %d" % (key, shapes[key]) for key in sorted(shapes))
            or "-"))
    write("")
    write("`출력이 바뀐 문서` 는 출력 바이트가 지금과 다른 문서다. `표지 줄뿐` 은 "
          "표지 두 꼴의 줄을 빼고 이어진 빈 줄을 하나로 접으면 같은 문서다 — 표지는 "
          "앞뒤에 빈 줄을 두고 나간다. `표지 + 빈 줄` 은 그래도 빈 줄의 자리가 다른 "
          "문서다.")
    blank = [(row["name"], name) for row in rows for name in VARIANTS
             if row["got"][name]["outside"][0] == "빈 줄"]
    if blank:
        write("")
        write("빈 줄의 자리가 다른 (문서, 갈래): %s" % " · ".join(
            "%s %s" % pair for pair in blank))
    lines = [(row["name"], name, row["got"][name]["outside"][1])
             for row in rows for name in VARIANTS
             if row["got"][name]["outside"][0] == "줄"]
    if lines:
        write("")
        write("그 밖의 줄이 바뀐 (문서, 갈래):")
        for doc, name, shape in lines:
            write("  %s · %s · %s" % (doc, name, " · ".join(
                "%s %d" % (key, shape[key]) for key in sorted(shape))))
    write("")


def section_refs(rows, refs, write) -> None:
    write("## 3. 갈래마다 세 기준 — 양방향")
    write("")
    write("`그대로` 는 쪽 수가 안 바뀐 문서, `거리 같음` 은 쪽 수는 바뀌었는데 "
          "기준과의 거리가 같은 문서다. `지금 맞는데 깨짐` 은 지금 우리 = 기준인데 "
          "갈래가 그 값을 벗어난 문서다. `지금` 줄은 모두 그대로다.")
    write("")
    write("### 3-0. 요약 — 가까워짐/멀어짐 · 맞음 앞 → 뒤 · 깨짐 · 차이 절댓값 합 "
          "앞 → 뒤")
    write("")
    write("| 갈래 | %s |" % " | ".join(
        "%s (%d) 가/멀 | 맞음 | 깨짐 | 차이 합" % (
            ref, sum(1 for row in rows if row["path"] in refs[ref]))
        for ref in REFS))
    write("|---|%s" % ("---|---|---:|---|" * len(REFS)))
    for name in VARIANTS:
        cells = []
        for ref in REFS:
            _, moves, hit0, hit1, broke, _, _, sum0, sum1 = tally(
                rows, refs[ref], name)
            cells.append("%d/%d | %d → %d | %d | %d → %d" % (
                moves["가까워짐"], moves["멀어짐"], hit0, hit1, broke,
                sum0, sum1))
        write("| %s | %s |" % (name, " | ".join(cells)))
    write("")
    for ref in REFS:
        write("### 3-%d. %s" % (REFS.index(ref) + 1, ref))
        write("")
        write("| 갈래 " + TALLY_HEAD)
        write("|---" + TALLY_RULE)
        for name in VARIANTS:
            write("| %s | %s |" % (name, tally_line(rows, refs[ref], name)))
        write("")
    write("### 3-%d. 차이 합을 가장 크게 늘린 문서 — 갈래 · 기준마다 셋 "
          "(늘어난 거리 · 문서)" % (len(REFS) + 1))
    write("")
    for name in VARIANTS:
        if name == "지금":
            continue
        write("%s — %s" % (name, " / ".join(
            "%s: %s" % (ref, " · ".join(
                "+%d %s" % item for item in sorted(
                    (item for item in shift(rows, refs[ref], name)
                     if item[0] > 0), key=lambda item: (-item[0], item[1]))[:3])
                or "없음") for ref in REFS)))
    write("")
    write("### 3-%d. 판정별 (캐시 문서) — (다) 의 cached_low 줄은 (가) · (나) 의 "
          "cached_low 줄과 같다" % (len(REFS) + 2))
    write("")
    write("| 갈래 | 판정 | 기준 " + TALLY_HEAD)
    write("|---|---|---" + TALLY_RULE)
    for name in VARIANTS:
        if name in ("지금", "(다)(가)", "(다)(나)"):
            continue
        for prov in ("cached", "cached_low"):
            part = [row for row in rows
                    if row["cached"] and row["prov"] == prov]
            for ref in REFS:
                write("| %s | %s | %s | %s |" % (
                    name, prov, ref, tally_line(part, refs[ref], name)))
    write("")


def _ratio(value) -> str:
    return "-" if value is None else "%.3f" % float(value)


def section_place(rows, refs, write) -> None:
    write("## 4. 틈의 자리 — 표 안 · 밖 · 문서 목록")
    write("")
    cached = [row for row in rows if row["cached"]]
    wide = [(row, gap) for row in cached for gap in row["gaps"]
            if gap["region"] in ("가", "나") and gap["height"] > 1]
    write("한 쪽을 넘는 틈 (가) · (나) %d 의 단위 — 가른 표의 행만 %d · 통째 표만 "
          "%d · 표 없음 %d · 섞임 %d"
          % (len(wide),
             sum(1 for _, gap in wide if gap["rows"] == gap["units"]),
             sum(1 for _, gap in wide if gap["tables"] == gap["units"]),
             sum(1 for _, gap in wide
                 if not gap["rows"] and not gap["tables"]),
             sum(1 for _, gap in wide
                 if gap["rows"] != gap["units"]
                 and gap["tables"] != gap["units"]
                 and (gap["rows"] or gap["tables"]))))
    write("")
    write("| 한 쪽을 넘는 틈 (가) · (나) | 가른 표의 행만 | 통째 표만 | 표 없음 | 섞임 "
          "| 합 |")
    write("|---|---:|---:|---:|---:|---:|")
    for label, keep in (("앞뒤 경계가 모두 캐시 — 한 쪽 구간",
                         lambda gap: gap["one"]),
                        ("앞뒤 경계가 모두 캐시 — 한쪽 끝이 단위 안",
                         lambda gap: gap["caches"] and not gap["one"]),
                        ("그 밖 (앞이나 뒤가 선언 · 문서 처음 · 꼬리)",
                         lambda gap: not gap["caches"])):
        part = [gap for _, gap in wide if keep(gap)]
        kinds = collections.Counter(
            "행" if gap["rows"] == gap["units"] else
            "표" if gap["tables"] == gap["units"] else
            "없음" if not gap["rows"] and not gap["tables"] else "섞임"
            for gap in part)
        write("| %s | %d | %d | %d | %d | %d |" % (
            label, kinds["행"], kinds["표"], kinds["없음"], kinds["섞임"],
            len(part)))
    write("")
    moved = [row for row in rows
             if any(row["var"][name] != row["base"] for name in VARIANTS)]
    write("### 4-1. 어느 갈래든 쪽 수를 바꾸는 문서 — 전부 (%d)" % len(moved))
    write("")
    write("`구간` 은 한 쪽 구간 수, `(라)` 의 R 은 끝 경계에 선언이 함께 없는 구간에서 "
          "끌어낸 값, `넘는 틈` 은 (가) · (나) 의 한 쪽을 넘는 틈 수다.")
    write("")
    names = [name for name in VARIANTS if name != "지금"]
    write("| 문서 | 판정 | 구간 | R_max | R_med | (라) R_max | (라) R_med | 넘는 틈 "
          "| 우리 | %s | Pages | LibreOffice | Word 실측 |" % " | ".join(names))
    write("|---|---|---:|---:|---:|---:|---:|---:|---:|%s---:|---:|---:|"
          % ("---:|" * len(names)))
    for row in moved:
        write("| %s | %s | %d | %s | %s | %s | %s | %d | %d | %s | %s |" % (
            row["name"], row["prov"],
            sum(1 for gap in row["gaps"] if gap["one"]),
            _ratio(row["r_max"]), _ratio(row["r_med"]),
            _ratio(row["r_max_nat"]), _ratio(row["r_med_nat"]),
            sum(1 for gap in row["gaps"]
                if gap["region"] in ("가", "나") and gap["height"] > 1),
            row["base"], " | ".join(str(row["var"][name]) for name in names),
            " | ".join(str(refs[ref].get(row["path"], "-")) for ref in REFS)))
    write("")
    placed = [row for row in rows
              if any(row["got"][name]["added"] for name in RULES)]
    write("### 4-2. 규칙이 경계를 넣은 문서 — 갈래마다 표 안/표 밖 (%d)"
          % len(placed))
    write("")
    write("| 문서 | %s |" % " | ".join(RULES))
    write("|---|%s" % ("---|" * len(RULES)))
    for row in placed:
        write("| %s | %s |" % (row["name"], " | ".join(
            "%d/%d" % (row["got"][name]["where"]["표 안"],
                       row["got"][name]["where"]["표 밖"])
            for name in RULES)))
    write("")


def write_tsv(name: str, rows, refs) -> None:
    """문서별 표 — 모든 문서. 탭으로 가른다."""
    head = (["문서", "판정", "캐시 경계", "한 쪽 구간", "R_max", "R_med",
             "(라) R_max", "(라) R_med", "한 쪽을 넘는 틈(가·나)", "우리"]
            + [n for n in VARIANTS if n != "지금"] + list(REFS))
    lines = ["\t".join(head)]
    for row in rows:
        lines.append("\t".join(str(cell) for cell in (
            row["name"], row["prov"], row["cache_bounds"],
            sum(1 for gap in row["gaps"] if gap["one"]),
            *("-" if row[key] is None else "%.4f" % float(row[key])
              for key in ("r_max", "r_med", "r_max_nat", "r_med_nat")),
            sum(1 for gap in row["gaps"]
                if gap["region"] in ("가", "나") and gap["height"] > 1),
            row["base"],
            *(row["var"][n] for n in VARIANTS if n != "지금"),
            *(refs[ref].get(row["path"], "-") for ref in REFS))))
    with open(name, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")


def main() -> int:
    if not PATHS:
        raise SystemExit(USAGE)
    sys.stderr.write("사본 03_src 묶음 해시 %s · 자리 %s · word2md.__file__ %r "
                     "· word2md.__path__ %s · pages.__file__ %s\n"
                     % (Q.TREE, Q.SRC, word2md.__file__,
                        list(word2md.__path__), pages.__file__))
    witness = Q.witnesses()
    order = sorted(PATHS, key=lambda path: Q._nfc(path).encode("utf-8"))
    rows = []
    for path in order:
        try:
            rows.append(study(path))
        except Mismatch as exc:
            raise SystemExit("자체 점검이 어긋났다: %s" % exc)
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
                     "표의 `ours` 열이 지금 우리 쪽 수와 다른 줄 %d"
                     % (os.path.basename(OPTS["--lo"]), _digest(OPTS["--lo"]),
                        total, lost, sum(1 for path, value in told.items()
                                         if value != base[path])))
    if OPTS["--word"]:
        refs["Word 실측"], told, total, odd, lost = load_word(
            OPTS["--word"], order)
        notes.append("Word 실측 — 표 %s (지문 %s) · 줄 %d · 목록에 없는 줄 %d · "
                     "정수가 아닌 줄 %d · 쓴 문서 %d · 표의 우리 쪽 열이 지금 우리 "
                     "쪽 수와 다른 줄 %d"
                     % (os.path.basename(OPTS["--word"]),
                        _digest(OPTS["--word"]), total, lost, odd,
                        len(refs["Word 실측"]),
                        sum(1 for path, value in told.items()
                            if value != base[path])))

    lines = []
    write = lines.append
    write("# Q-170 — 쪽: 틈 추정의 여유를 문서에서 끌어내는 측정 (측정 전용 · "
          "F-146)")
    write("")
    write("03_src 묶음 해시 %s · 도구 05_external/tools/q170_margin.py "
          "(q140_jumps.py 를 불러 쓴다) · 문서 차례는 NFC 경로 차례" % Q.TREE)
    write("명령 (저장소 뿌리에서): python3 -I -B 05_external/tools/"
          "q170_margin.py --src <사본/03_src> -l <경로 목록> --lo "
          "05_external/results/Q149_lo_pages.tsv --word "
          "05_external/results/Q151_word_pages.tsv --tsv "
          "05_external/results/Q170_report.tsv")
    write("  사본 = `git archive fc94fb3 03_src` · 경로 목록 = `find "
          "05_external/data 00_test -name '*.docx' ! -name '~$*' | LC_ALL=C "
          "sort`")
    write("목록 — 경로 %d · 지문 %s · 변환 %d · 실패 0 (실패하면 멈춘다)"
          % (len(PATHS), Q._print_of(PATHS), len(rows)))
    write("갈래 — %s (도구 머리말)" % " · ".join(VARIANTS))
    write("자체 점검 (어긋나면 멈춘다 — 여기까지 왔으면 모두 맞았다) — ① ② ③ ⑤ ⑥ "
          "문서 %d / %d (블록 %d) · ④ 행으로 가른 표 %d (문서 %d)"
          % (len(rows), len(order), sum(row["blocks"] for row in rows),
             sum(row["split"] for row in rows),
             sum(1 for row in rows if row["split"])))
    odd = [row for row in rows if row["p1"] != row["base"]]
    write("지금 출력의 가장 큰 쪽이 P₁ 쪽 수와 다른 문서 %d%s (멈추지 않는다 — "
          "도구 머리말)" % (len(odd), "".join(
              " · %s (P₁ %d · 출력 %d · %s)" % (
                  row["name"], row["p1"], row["base"], row["prov"])
              for row in odd)))
    apart = [(row, name) for row in rows for name in VARIANTS
             if row["var"][name] != row["got"][name]["ends"]]
    write("갈래 출력의 가장 큰 쪽이 그 쪽 라벨의 끝과 다른 (문서, 갈래) %d — 지금도 "
          "다른 문서의 것 %d · 그 밖 %d%s"
          % (len(apart), sum(1 for row, _ in apart if row in odd),
             sum(1 for row, _ in apart if row not in odd), "".join(
                 " · %s %s" % (row["name"], name)
                 for row, name in apart if row not in odd)))
    write("넣지 않은 값 = 지금 제품 — 갈래 `지금` 의 쪽 수가 수정 없는 사본의 쪽 수와 "
          "다른 문서 %d" % sum(1 for row in rows
                               if row["var"]["지금"] != row["base"]))
    for line in witness:
        write("⑦ " + line)
    for line in notes:
        write("기준 " + line)
    write("")
    section_head(rows, refs, write)
    section_one(rows, write)
    section_rules(rows, refs, write)
    section_refs(rows, refs, write)
    section_place(rows, refs, write)
    if OPTS["--tsv"]:
        write_tsv(OPTS["--tsv"], rows, refs)
    sys.stdout.write("\n".join(lines) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
