# -*- coding: utf-8 -*-
"""**DC** — 표를 띠와 본문 구간으로 나누고 띠 제목을 고른다. 순수 함수다.

## 자르는 것은 분석용이고 출력용이 아니다

A-2 가 표 중간을 실제로 잘라 출력하다가 결함 네 갈래를 냈다 (D-48 의 A~D —
머리 중복 · 문맥 단절 · 구간 제목을 머리로 오인). 그래서 **구간은 라벨로만
남기고 출력은 D-48 대로 한 표로 둔다.** 이 모듈을 읽는 쪽은 `D1` 하나뿐이다.

## 나누기

    ① 가장자리를 뗀다        `canon.analyze` 의 `edge`
    ② 띠                     남은 행 가운데 **전폭 행**이고 **빈 행이 아닌**
                             것들. 이어진 것은 하나의 띠로 묶는다
    ③ 본문 구간              띠와 띠 사이의 행들

**자르는 근거는 선언된 전폭 행뿐이다.** `canon` 의 `full` 은 `gridSpan` ·
`vMerge` · `gridBefore/After` 만 읽으므로 자동으로 그렇게 된다 — 선(괘선)으로
드러나는 "숨은 병합" 은 측정에서만 쓰고 여기서는 **쓰지 않는다** (T1b-1 의
실패 모드: 머리 행만 세로선을 가진 표가 통째로 1열로 접힌다).

**빈 행은 자르는 근거가 아니다.** 빈 행에서도 자르면 빈 행만으로 된 구간이
사라지거나 생겨 수가 양쪽으로 흔들린다 (DC-2 실측: 늘어나는 표 28개 · +79 ·
줄어드는 표 2개 · −163).

## 띠 제목

여러 행으로 된 띠에서는 **같은 표의 한 행짜리 띠들과 서식이 같은 행**을 제목
행으로 본다. 구간에는 바로 위 띠의 **가장 가까운** 제목 행을 붙인다. 한 행짜리
띠가 없으면 띠의 **첫 행**을 쓴다.

실측 근거 — `이력서_작성본 body[0]` 의 띠 `r19~r22` 는 `자 기 소 개` ·
산문 · `개인정보 수집·이용 동의` · 산문이다. 첫 행을 쓰면 `r23` 구간의 제목이
`자 기 소 개` 가 되어 **한 절 어긋난다.** 한 행짜리 띠 `r5`·`r10`·`r15` 의
서식과 같은 행은 `r19`·`r21` 이고 가장 가까운 것이 `r21` 이다.

## 서식을 어떻게 읽는가 — **칸의 직접 선언만** 본다

`(굵게, 음영, 정렬, 크기)` 네 쌍이다. 음영은 `w:tcPr/w:shd` 직접 선언만 읽고
**표 스타일의 조건부 음영은 읽지 않는다.** 한 표 안의 행끼리 견주는 자리여서
그래도 같은 답이 나온다 —

* `wholeTable` 음영은 **모든 행에 똑같이** 걸리므로 비교에서 상쇄된다
* `band*Horz`(줄무늬)는 머리 판정 기준(`05_external/HEADER_CRITERION.md` §2-2)이
  **빼라고** 정한 것이므로 애초에 넣지 않는다

그래서 `styles.xml` 의 조건부 서식을 제품 코드로 끌어오지 않는다.
"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

from .. import canon as _canon
from .. import ir0
from . import stats as _stats

# 한 행의 서식. (굵게, 음영, 정렬, 크기)
Shape = Tuple[bool, bool, Optional[str], Optional[int]]


def _shaded(cell: ir0.Cell) -> bool:
    """칸이 **직접 선언한** 음영. `dla/stats.py:header_row` 와 같은 읽기다."""
    shd = cell.props.get("tcPr/shd")
    if shd is None:
        return False
    if shd.get("fill", "auto") not in ("auto", "nil", ""):
        return True
    return shd.val not in ("clear", "nil", "")


def _jc(para: ir0.Paragraph) -> Optional[str]:
    prop = para.props.get("pPr/jc")
    return prop.val if prop is not None else None


def cell_shape(cell: ir0.Cell) -> Optional[Shape]:
    """칸 하나의 서식. 글자가 없으면 `None`."""
    paras = [b for b in cell.blocks
             if isinstance(b, ir0.Paragraph) and b.text.strip()]
    if not paras:
        return None
    marks = {_jc(p) for p in paras}
    return (all(_stats.para_bold(p) for p in paras),
            _shaded(cell),
            marks.pop() if len(marks) == 1 else None,
            _stats.para_size(paras[0]))


def row_shape(row: ir0.Row) -> Optional[Shape]:
    """행 하나의 서식 — 글자 있는 칸들의 **최빈**. 같은 수면 먼저 나온 것.

    DC-3 의 `mode`(행 단위 최빈)와 같은 줄이기다.
    """
    got = [x for x in (cell_shape(c) for c in row.cells) if x is not None]
    if not got:
        return None
    best, count = None, 0
    for value in got:
        here = got.count(value)
        if here > count:
            best, count = value, here
    return best


def bands(table: ir0.Table, keep: Sequence[int], full: Sequence[int],
          blank: Sequence[int]) -> Tuple[Tuple[int, ...], ...]:
    """이어진 전폭 행을 띠로. **빈 행은 띠가 아니다.**"""
    live = set(full) - set(blank)
    out: List[List[int]] = []
    for row in keep:
        if row not in live:
            continue
        if out and row == out[-1][-1] + 1:
            out[-1].append(row)
        else:
            out.append([row])
    return tuple(tuple(one) for one in out)


def pieces(keep: Sequence[int],
           cut: Sequence[int]) -> Tuple[Tuple[int, ...], ...]:
    """자르는 행을 뺀 뒤 남는 연속 구간."""
    stop = set(cut)
    out: List[List[int]] = []
    for row in keep:
        if row in stop:
            out.append([])
            continue
        if out and out[-1]:
            out[-1].append(row)
        else:
            out.append([row])
    return tuple(tuple(one) for one in out if one)


def title_of(table: ir0.Table, band: Sequence[int],
             solo: Sequence[Shape]) -> int:
    """띠 하나의 제목 행. 없으면 띠의 첫 행."""
    if len(band) == 1:
        return band[0]
    want = set(solo)
    hit = [r for r in band if row_shape(table.rows[r]) in want] if want else []
    return hit[-1] if hit else band[0]


def split(table: ir0.Table, shape=None):
    """`(띠, 본문 구간, 구간마다의 제목 행)`. 제목이 없으면 `-1`."""
    got = shape if shape is not None else _canon.analyze(table)
    edge = set(got.edge)
    keep = [r for r in range(len(table.rows)) if r not in edge]
    band = bands(table, keep, got.full, got.blank)
    cut = [r for one in band for r in one]
    segs = pieces(keep, cut)
    solo = [x for x in (row_shape(table.rows[one[0]])
                        for one in band if len(one) == 1) if x is not None]
    titles: List[int] = []
    for seg in segs:
        above = [one for one in band if one[-1] < seg[0]]
        titles.append(title_of(table, above[-1], solo) if above else -1)
    return band, segs, tuple(titles)
