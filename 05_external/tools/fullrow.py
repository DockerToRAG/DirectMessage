# -*- coding: utf-8 -*-
"""전폭 행 — 측정 쪽의 **한 벌**. 제품의 판정을 읽지 않는다.

    전폭 행   그 행의 **`·`(행 밖)가 아닌 칸 전부**를 원점 하나가 덮는 행

여기 모인 자리들은 전에 전폭을 **표의 폭과 직접 비교**해 갈랐다 —
`선언이 0 에서 폭까지` 또는 `gridSpan == 폭`. `gridBefore`·`gridAfter` 로 양
끝이 행 밖인 행은 살아 있는 칸을 **전부** 덮어도 폭에 모자라 전폭이 아닌 쪽으로
떨어진다. 그 갈래 이름이 결론을 만들었다 (D-97).

## 제품과 **독립이다**

`canon`·`grid` 를 import 하지 않는다 (AGENTS §6.5). `ir0` 의 **선언만** 읽어
격자를 여기서 다시 세운다 — 두 벌이 독립이어야 대조가 뜻을 갖는다. 두 벌이 같은
답을 내는지는 `04_check/fullrow.py` 가 전수로 본다.

## 격자를 세우는 규약

`gridBefore`·`gridAfter` 는 그 행이 **격자 칸을 비운다**는 선언이므로 행 밖
(`None`)으로 둔다. `gridSpan` 과 옛 `hMerge` 는 왼쪽 원점에, `vMerge=continue`
는 **위 행의 같은 칸** 원점에 붙인다. 폭은 `tblGrid` 와 실측 폭의 큰 쪽이다 —
`tblGrid` 가 비거나 모자란 표가 있다.
"""

from __future__ import annotations

import os
import sys
from typing import Dict, List, Optional, Tuple

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0                                     # noqa: E402

# 행 밖 칸의 표시. 원점 지도에서는 `None` 이다
OUT = "·"

# 격자 한 칸의 원점 좌표, 또는 행 밖
Origin = Optional[Tuple[int, int]]


def _int(props, key: str) -> int:
    prop = props.get(key)
    if prop is None:
        return 0
    try:
        return max(int(prop.val or "0"), 0)
    except (TypeError, ValueError):
        return 0


def _span(cell: ir0.Cell) -> int:
    return max(int(cell.grid_span or 1), 1)


def _h_merge(cell: ir0.Cell) -> str:
    """옛 방식의 가로 병합. `restart` · `continue` · `""`."""
    prop = cell.props.get("tcPr/hMerge")
    if prop is None:
        return ""
    return prop.val or "continue"


def width_of(table: ir0.Table) -> int:
    """격자 폭 — `tblGrid` 와 실측 폭의 큰 쪽."""
    extent = 0
    for row in table.rows:
        extent = max(extent,
                     _int(row.props, "trPr/gridBefore")
                     + sum(_span(c) for c in row.cells)
                     + _int(row.props, "trPr/gridAfter"))
    return max(len(table.grid), extent)


def origins(table: ir0.Table
            ) -> Tuple[Tuple[List[Origin], ...], Dict[Tuple[int, int],
                                                      ir0.Cell], int]:
    """`(행마다의 원점 지도, 원점 → 셀, 폭)`. 행 밖 칸은 `None` 이다."""
    width = width_of(table)
    grid: List[List[Origin]] = [[None] * width for _ in table.rows]
    owner: Dict[Tuple[int, int], ir0.Cell] = {}
    for r, row in enumerate(table.rows):
        cursor = _int(row.props, "trPr/gridBefore")
        prev: Origin = None
        for cell in row.cells:
            wide = _span(cell)
            kind = _h_merge(cell)
            for step in range(wide):
                column = cursor + step
                if column >= width:
                    break
                if cell.v_merge == "continue" and r > 0:
                    grid[r][column] = grid[r - 1][column]
                elif step > 0 or (kind == "continue" and prev is not None):
                    grid[r][column] = prev if step == 0 else (r, cursor)
                else:
                    grid[r][column] = (r, column)
                    owner[(r, column)] = cell
            if kind != "continue" or prev is None:
                prev = grid[r][cursor] if cursor < width else None
            cursor += wide
    return tuple(grid), owner, width


def is_full_row(row: List[Origin]) -> bool:
    """전폭 행 — 행 밖이 아닌 칸 **전부**를 원점 하나가 덮는다."""
    live = [here for here in row if here is not None]
    if not live:
        return False
    return all(here == live[0] for here in live)


def full_rows(table: ir0.Table) -> Tuple[int, ...]:
    """전폭 행의 번호. **오름차순**이다 (결정성)."""
    grid, _owner, _width = origins(table)
    return tuple(index for index, row in enumerate(grid)
                 if is_full_row(row))


def full_cells(table: ir0.Table) -> Tuple[Tuple[int, ir0.Cell, int], ...]:
    """`(전폭 행의 번호, 그 행을 덮는 원점 셀, 덮은 칸 수)`.

    덮은 칸 수는 그 행의 **행 밖이 아닌 칸**의 수다 — 격자 폭이 아니다.
    원점을 찾을 수 없는 행은 뺀다 (위에서 끌어온 칸만으로 된 행).
    """
    grid, owner, _width = origins(table)
    out: List[Tuple[int, ir0.Cell, int]] = []
    for index, row in enumerate(grid):
        if not is_full_row(row):
            continue
        live = [here for here in row if here is not None]
        if live[0] in owner:
            out.append((index, owner[live[0]], len(live)))
    return tuple(out)
