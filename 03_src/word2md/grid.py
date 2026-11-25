# -*- coding: utf-8 -*-
"""표의 **격자 기하**. `ir0` 만 읽는 순수 구조 유도이고 정책이 없다 (D-39).

## 왜 모듈 하나인가

논리 열은 Emit 만의 셈이 아니다 — 가짜 병합 판정, 조각 나누기, 머리 합치기가
모두 같은 좌표계를 쓴다. 두 벌로 두면 한쪽만 고쳐져 판정이 갈린다
(`dla/stats.py:header_row` 의 "읽는 자리가 둘이다" 와 같은 이유다).

## 논리 열이란

행마다 셀의 격자 시작·끝 경계를 둔다. 표의 **모든 행이 실제로 쓴** 경계만
모아 열을 다시 잡는다. 그 안에서 셀의 폭이 `ℓ` 이고 **`ℓ ≥ 2` 일 때만 진짜
병합**이다.

    격자 8열                 논리 5열
    r0  [8]                  r0  [5]
    r1  [2,1,2,1,2]          r1  [1,1,1,1,1]   ← gridSpan 2 인데 ℓ=1 이다
                                                 (가짜 병합)

실측(`05_external/TABLE_STAGE1_CRITERION.md` §2): `gridSpan > 1` 셀 1,789개
가운데 **180개(10.1%)가 `ℓ = 1`** 이고, 그것이 되풀이한 글자가 **6,919자**다.

## `gridBefore`·`gridAfter` 를 쓰지 않는다

`emit._grid` 가 그것을 무시하고 모든 행을 0열부터 놓아 왔다. 같은 규약을
지켜 **배치를 바꾸지 않는다** — 고치는 것은 별개의 결함이고 별개의 커밋이다.
## `gridBefore`·`gridAfter` 를 쓴다 (D-51 · F-25 종결)

A-1(D-39) 때는 **쓰지 않았다** — `emit._grid` 가 그것을 무시해 왔고, 같은
규약을 지켜 배치를 바꾸지 않으려 했다. T2-3 에서 고쳤다. `gridBefore` 가
있는 행의 칸을 **격자상의 제자리**에 놓고, 비는 칸은 `layout` 이 `None`
으로 두어 **빈 칸으로 출력**한다.

실측으로 `gridBefore` 는 외부 7문서 · `gridAfter` 는 6문서에만 있다.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence, Tuple

from . import ir0

# 행 하나의 셀 자리. (시작 경계, 끝 경계, 셀)
Span = Tuple[int, int, ir0.Cell]


def _before(row: ir0.Row) -> int:
    """`w:trPr/w:gridBefore` — 그 행이 **앞쪽 격자 칸을 비운다**는 선언."""
    prop = row.props.get("trPr/gridBefore")
    if prop is None:
        return 0
    try:
        return max(int(prop.val or "0"), 0)
    except (TypeError, ValueError):
        return 0


def spans(table: ir0.Table) -> Tuple[Tuple[Span, ...], ...]:
    """행마다 셀의 격자 시작·끝 경계. **`gridBefore` 에서 센다** (D-51).

    전에는 모든 행을 0열부터 셌다. 그래서 `gridBefore` 가 있는 행의 칸이
    **왼쪽으로 밀려** 열이 어긋났다 (**F-25**). 실측 — `gridBefore` 151개 ·
    7문서 · `gridAfter` 728개 · 6문서.

    `gridAfter` 는 **셀 수에서 저절로 나온다** — 행의 셀이 격자 끝까지
    닿지 않으면 `layout` 이 그 자리를 `None` 으로 둔다.
    """
    out: List[Tuple[Span, ...]] = []
    for row in table.rows:
        cursor = _before(row)
        here: List[Span] = []
        for cell in row.cells:
            here.append((cursor, cursor + max(cell.grid_span, 1), cell))
            cursor += max(cell.grid_span, 1)
        out.append(tuple(here))
    return tuple(out)


def columns(table: ir0.Table,
            rows: Optional[Sequence[int]] = None) -> Tuple[int, ...]:
    """논리 열 경계. **정렬해서** 낸다 — `set` 순회를 출력에 쓰지 않는다.

    `rows` 를 주면 **그 행들만** 본다. 조각(전폭 행 사이 구간)마다 다시
    부르는 자리가 그것이다 (D-42 규칙 5) — 표 전체로 보면 모든 경계가
    쓰이지만 조각 안에서는 안 쓰이는 경계가 있다. 실측
    `이력서_작성본 body[0]`: 표 전체 8열 · 조각별 5·5·5·4·2열.
    """
    marks = set()
    every = spans(table)
    want = range(len(every)) if rows is None else rows
    for index in want:
        for start, end, _ in every[index]:
            marks.add(start)
            marks.add(end)
    return tuple(sorted(marks))


def width(table: ir0.Table,
          rows: Optional[Sequence[int]] = None) -> int:
    """논리 열 수."""
    return max(0, len(columns(table, rows)) - 1)


def _has_picture(cell: ir0.Cell) -> bool:
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(item, (ir0.Drawing, ir0.Chart))
                   for item in block.inlines):
                return True
    return False


def layout(table: ir0.Table, rows: Optional[Sequence[int]] = None
           ) -> Tuple[Tuple[Optional[ir0.Cell], ...], ...]:
    """논리 열 격자. 셀을 **논리 폭만큼** 채운다 (D-39).

    세로 병합(`vMerge=continue`)은 위 칸을 끌어내린다. 다만 **그림이 든 칸은
    끌어내리지 않는다** — 그림은 레코드를 완결시키는 값이 아니고, 실측에서
    증명사진 한 장이 슬롯 8칸을 차지했다.

    첫 행의 `continue` 는 끌어올 위가 없으므로 **그 칸을 그대로 둔다** (전과
    같다 — `_grid` 도 `out` 이 비면 셀 자신을 넣었다).

    `rows` 를 주면 그 행들만, **준 순서대로** 낸다. 세로 병합은 그 안에서의
    바로 위 행을 본다 — 조각 밖의 행은 보지 않는다.
    """
    marks = columns(table, rows)
    index: Dict[int, int] = {mark: n for n, mark in enumerate(marks)}
    span = max(0, len(marks) - 1)
    every = spans(table)
    want = list(range(len(every))) if rows is None else list(rows)
    out: List[List[Optional[ir0.Cell]]] = []
    for place in want:
        line: List[Optional[ir0.Cell]] = [None] * span
        for start, end, cell in every[place]:
            lo = index.get(start)
            hi = index.get(end)
            if lo is None or hi is None:
                continue              # `rows` 밖의 경계. 조각에 속하지 않는다
            for column in range(lo, min(hi, span)):
                line[column] = cell
        out.append(line)

    for depth, line in enumerate(out):
        for column in range(span):
            cell = line[column]
            if cell is None or cell.v_merge != "continue":
                continue
            if depth == 0:
                continue                      # 끌어올 위가 없다
            above = out[depth - 1][column]
            line[column] = (None if above is not None and _has_picture(above)
                            else above)
    return tuple(tuple(line) for line in out)
