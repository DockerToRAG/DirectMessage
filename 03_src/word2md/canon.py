# -*- coding: utf-8 -*-
"""표의 **정규형 격자**. `ir0` 와 `grid` 만 읽는 순수 함수다 (D-49).

## 왜 격자를 먼저 만드는가

OOXML 은 표의 **기하**(격자·병합)는 정확히 선언하지만 **의미**(머리 행 ·
구역 제목 · 라벨 칸)는 선언하지 않는다. 그런데 같은 모양이 여러 방식으로
적힌다 — 가로 병합은 `gridSpan` 과 옛 `hMerge`, 세로 병합은 `vMerge`,
행의 시작·끝은 `gridBefore`·`gridAfter` 다.

판별 규칙이 표기 방식마다 갈라지면서 복잡해졌다. **A-4 의 `own`·`carry`·
`thin` 분기와 `heady_row` 가 그 예**이고, 그 분기가 결함 A~D 를 낳아
D-48 에서 전부 지웠다.

그래서 표를 **먼저 기호 격자로 옮기고 판별은 그 격자 위에서만 한다.**
표기 방식의 차이는 격자를 만드는 단계에서 **한 번만** 흡수한다.

## 원본을 바꾸지 않는다

IR₀ 의 선언(`gridSpan`·`vMerge` …)을 그대로 두고 격자는 **매번 다시
계산하는 파생 보기**다 (I3). 판정은 DLA 의 라벨로 남고, 실제 변형은
Materialize 가 한다.

## 기호

    ■  내용이 있는 원점 칸
    □  빈 원점 칸
    ←  gridSpan(또는 hMerge)으로 왼쪽 원점에 덮인 칸
    ↑  vMerge continue 로 위쪽 원점에 덮인 칸
    ·  gridBefore / gridAfter 로 행 밖인 칸

## 확정된 규칙 (T1a…T1a-5 의 측정으로 정했다)

    전폭 행    `·` 가 아닌 칸 전부를 원점 하나가 덮는 행
    본문 행    전폭 행도 아니고 완전히 빈 행도 아닌 행
    가장자리   첫 본문 행 앞과 마지막 본문 행 뒤. **한 번만** 뗀다
    퇴화       원래 행이 1개 **∨** 가장자리를 뗀 뒤 본문 행이 0개
    레코드 후보 c′ ≤ 1 **이거나** 같은 서명이 떨어진 두 구간 이상에 되풀이
    서식 후보  그 밖

**좌우 전폭 열은 떼지 않는다.** 떼면 연쇄로 표가 무너진다 — T1a-2 에서
22표가 퇴화로 떨어졌고 그 가운데 19표가 이 연쇄 때문이었다.

`c′` 는 **본문 행 사이**의 변화점 수다. 전폭 행과 빈 행은 세지 않는다.
"""

from __future__ import annotations

import dataclasses
from typing import Dict, List, Optional, Tuple

from . import ir0

FILL, VOID, LEFT, UP, OUT = "■", "□", "←", "↑", "·"
KINDS = ("퇴화", "레코드 후보", "서식 후보")

# 원점 좌표 또는 `행 밖` 표시
Origin = Optional[Tuple[int, int]]
# 원점 좌표 → **그 자리를 선언한 셀**
Cells = Dict[Tuple[int, int], ir0.Cell]


@dataclasses.dataclass(frozen=True)
class Canon:
    """표 하나의 정규형 격자와 그 위의 판별."""

    width: int = 0                      # 격자 열 수
    grid: Tuple[str, ...] = ()          # 행마다 기호 문자열
    sigs: Tuple[Tuple[int, ...], ...] = ()   # 행 서명 (논리 열 단위)
    logical: int = 0                    # 논리 열 수
    full: Tuple[int, ...] = ()          # 전폭 행
    blank: Tuple[int, ...] = ()         # 완전히 빈 행
    body: Tuple[int, ...] = ()          # 본문 행
    edge: Tuple[int, ...] = ()          # 가장자리로 떼는 행
    kind: str = ""                      # 퇴화 | 레코드 후보 | 서식 후보
    cprime: Optional[int] = None        # 본문 행 사이의 변화점
    repeat: Optional[bool] = None       # 되풀이가 있는가
    dots: int = 0                       # `·` 칸 수
    note: Tuple[str, ...] = ()          # 격자를 만들며 적은 것


def _int(props, key: str) -> int:
    prop = props.get(key)
    if prop is None:
        return 0
    try:
        return int(prop.val or "0")
    except (TypeError, ValueError):
        return 0


def _text(blocks) -> str:
    out = []
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    out.append(_text(cell.blocks))
        elif isinstance(block, ir0.Sdt):
            out.append(_text(block.blocks))
    return "".join(out)


def _pictured(blocks) -> bool:
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(item, (ir0.Drawing, ir0.Chart))
                   for item in block.inlines):
                return True
        elif isinstance(block, ir0.Sdt):
            if _pictured(block.blocks):
                return True
    return False


def filled(cell: ir0.Cell) -> bool:
    """내용이 있는가 — 글자 · 그림 · 중첩 표 가운데 하나."""
    if _text(cell.blocks).strip() or _pictured(cell.blocks):
        return True
    return any(isinstance(b, ir0.Table) for b in cell.blocks)


def _h_merge(cell: ir0.Cell) -> str:
    """옛 방식의 가로 병합. `restart` · `continue` · `""`."""
    prop = cell.props.get("tcPr/hMerge")
    if prop is None:
        return ""
    return prop.val or "continue"


def build_cells(table: ir0.Table):
    """기호 격자 · 원점 지도 · 폭 · 메모 · **원점의 셀**.

    `(grid, origin, width, note, cells)`. 격자 좌표를 셀로 잇는 자리는
    여기 하나다 — 부르는 쪽이 자기 지도를 따로 만들면 좌표계가 또 갈린다
    (D-98).
    """
    width = len(table.grid)
    extent = 0
    for row in table.rows:
        extent = max(extent,
                     _int(row.props, "trPr/gridBefore")
                     + sum(max(c.grid_span, 1) for c in row.cells)
                     + _int(row.props, "trPr/gridAfter"))
    note: List[str] = []
    if width == 0:
        width = extent
        if extent:
            note.append("tblGrid 가 비어 실측 폭 %d 을 썼다" % extent)
    elif extent > width:
        note.append("tblGrid %d < 실측 폭 %d" % (width, extent))
        width = extent

    mark: List[List[str]] = [[OUT] * width for _ in table.rows]
    origin: List[List[Origin]] = [[None] * width for _ in table.rows]
    cells: Cells = {}
    for r, row in enumerate(table.rows):
        before = _int(row.props, "trPr/gridBefore")
        cursor = before
        prev: Origin = None
        for cell in row.cells:
            wide = max(cell.grid_span, 1)
            kind = _h_merge(cell)
            start = cursor
            for step in range(wide):
                column = cursor + step
                if column >= width:
                    break
                if cell.v_merge == "continue" and r > 0:
                    mark[r][column] = UP
                    origin[r][column] = origin[r - 1][column]
                elif step > 0 or (kind == "continue" and prev is not None):
                    mark[r][column] = LEFT
                    origin[r][column] = prev if step == 0 else (r, start)
                else:
                    mark[r][column] = FILL if filled(cell) else VOID
                    origin[r][column] = (r, column)
                    cells[(r, column)] = cell
            if kind != "continue" or prev is None:
                prev = origin[r][start] if start < width else None
            cursor += wide
    return mark, origin, width, tuple(note), cells


def build(table: ir0.Table):
    """기호 격자와 원점 지도. `(grid, origin, width, note)`.

    `build_cells` 의 앞 넷이다 — 셀이 필요한 쪽은 그쪽을 부른다.
    """
    mark, origin, width, note, _cells = build_cells(table)
    return mark, origin, width, note


def cell_at(mark_row, origin_row, cells: Cells,
            column: int) -> Optional[ir0.Cell]:
    """격자 열 하나를 **덮은 셀**. `·`(행 밖)이면 `None`.

    `←`·`↑` 칸에서는 **원점의 셀**을 돌려준다 — 내용을 담은 칸이 그쪽이고,
    병합은 그 내용이 여러 열에 걸쳐 있다는 선언이다.
    """
    if mark_row[column] == OUT:
        return None
    base = origin_row[column]
    return None if base is None else cells.get(base)


def check(mark, origin, width: int) -> Tuple[str, ...]:
    """모든 칸이 기호를 하나 갖고, 모든 `←`·`↑` 가 원점에 닿는가."""
    bad: List[str] = []
    for r in range(len(mark)):
        for c in range(width):
            here = mark[r][c]
            if here not in (FILL, VOID, LEFT, UP, OUT):
                bad.append("r%dc%d 에 기호가 없다" % (r, c))
            elif here in (LEFT, UP):
                base = origin[r][c]
                if base is None:
                    bad.append("r%dc%d 의 %s 가 원점에 닿지 않는다"
                               % (r, c, here))
                elif mark[base[0]][base[1]] not in (FILL, VOID):
                    bad.append("r%dc%d 의 원점 r%dc%d 가 원점이 아니다"
                               % (r, c, base[0], base[1]))
    return tuple(bad)


def _key(mark_row, origin_row, column):
    return ("out",) if mark_row[column] == OUT else origin_row[column]


def row_bounds(mark_row, origin_row, width: int) -> Tuple[int, ...]:
    """행 하나의 열 경계 — **그 행에서 원점이 바뀌는 자리**와 양 끝.

    경계의 정의는 여기 하나다 — `bounds` 는 이것을 모든 행에 대해 합친다.
    표 나누기(D-130)가 구역마다 이것을 합친다.
    """
    marks = {0, width}
    for c in range(1, width):
        if _key(mark_row, origin_row, c) != _key(mark_row, origin_row, c - 1):
            marks.add(c)
    return tuple(sorted(marks))


def bounds(mark, origin, width: int) -> Tuple[int, ...]:
    """논리 열 경계 — **어느 행에서든 원점이 바뀌는 자리.**"""
    marks = {0, width}
    for r in range(len(mark)):
        marks.update(row_bounds(mark[r], origin[r], width))
    return tuple(sorted(marks))


def signature(mark_row, origin_row, marks) -> Tuple[int, ...]:
    """행 서명 — 같은 원점이 덮는 연속 **논리 열**을 폭으로 묶는다.

    `·` 구간도 하나의 구간으로 친다.
    """
    out: List[int] = []
    run, key = 0, object()
    for index in range(len(marks) - 1):
        here = _key(mark_row, origin_row, marks[index])
        if run and here == key:
            run += 1
        else:
            if run:
                out.append(run)
            run, key = 1, here
    if run:
        out.append(run)
    return tuple(out)


def is_full(mark_row, origin_row, width: int) -> bool:
    """전폭 행 — `·` 가 아닌 칸 **전부**를 원점 하나가 덮는다."""
    live = [c for c in range(width) if mark_row[c] != OUT]
    if not live:
        return False
    first = origin_row[live[0]]
    return all(origin_row[c] == first for c in live)


def is_blank(table: ir0.Table, index: int) -> bool:
    """완전히 빈 행 — 어느 칸에도 내용이 없다."""
    return not any(filled(cell) for cell in table.rows[index].cells)


def _runs(seq):
    out: List[List] = []
    for item in seq:
        if out and out[-1][0] == item:
            out[-1][1] += 1
        else:
            out.append([item, 1])
    return out


# 퇴화 분류명. **상수로 둔다** — 글자를 두 곳에 적으면 한쪽만 고쳐진다.
# 정의는 D-52 다: 원래 행이 1개 ∨ 가장자리를 뗀 뒤 본문 행이 0개 ∨
# 격자 검사 실패
DEGENERATE = "퇴화"


def analyze(table: ir0.Table) -> Canon:
    """정규형 격자와 그 위의 판별. **순수 함수다.**"""
    mark, origin, width, note = build(table)
    bad = check(mark, origin, width)
    marks = bounds(mark, origin, width)
    rows = list(range(len(table.rows)))
    sigs = tuple(signature(mark[r], origin[r], marks) for r in rows)
    full = tuple(r for r in rows if is_full(mark[r], origin[r], width))
    blank = tuple(r for r in rows if is_blank(table, r))
    body = tuple(r for r in rows
                 if r not in set(full) and r not in set(blank))
    lines = tuple("".join(line) for line in mark)
    dots = sum(line.count(OUT) for line in lines)
    base = dict(width=width, grid=lines, sigs=sigs,
                logical=max(0, len(marks) - 1), full=full, blank=blank,
                body=body, dots=dots, note=note + bad)
    # **퇴화 = 원래 행이 1개 ∨ 가장자리를 뗀 뒤 본문 행이 0개** (D-52).
    #
    # 전에는 "본문 행이 1개 이하" 였다. 그 가설은 **측정으로 기각됐다** —
    # 본문 행 1개인 23표 가운데 **21표**가 표로 남아야 하는 반례다
    # (빈칸 양식 20 · 나뉜 표의 머리 1). 1개는 퇴화가 아니다.
    if bad or not body or len(rows) <= 1:
        return Canon(edge=tuple(rows), kind=DEGENERATE, **base)

    keep = list(range(body[0], body[-1] + 1))
    edge = tuple(r for r in rows if r not in set(keep))
    inner = [r for r in keep if r in set(body)]

    seq = [sigs[r] for r in inner]
    cprime = sum(1 for n in range(1, len(seq)) if seq[n] != seq[n - 1])
    seen: Dict[Tuple[int, ...], int] = {}
    repeat = False
    for value, _count in _runs(seq):
        seen[value] = seen.get(value, 0) + 1
        if seen[value] >= 2:
            repeat = True
    kind = "레코드 후보" if (cprime <= 1 or repeat) else "서식 후보"
    return Canon(edge=edge, kind=kind, cprime=cprime, repeat=repeat, **base)


def flow(got: Canon) -> Tuple[str, Tuple[str, ...]]:
    """압축 서명 흐름과 서명 사전. **진단용**이고 판정에 쓰지 않는다."""
    keep = [r for r in range(len(got.grid)) if r not in set(got.edge)]
    name: Dict[Tuple[int, ...], str] = {}
    order: List[Tuple[int, ...]] = []
    seq: List[str] = []
    for r in keep:
        if r in set(got.full):
            seq.append("[전폭]")
        elif r in set(got.blank):
            seq.append("[빈]")
        else:
            key = got.sigs[r]
            if key not in name:
                name[key] = (chr(ord("A") + len(order)) if len(order) < 26
                             else "Z%d" % (len(order) - 25))
                order.append(key)
            seq.append(name[key])
    text = " ".join(a if n == 1 else "%s×%d" % (a, n) for a, n in _runs(seq))
    return text, tuple("%s=%s" % (name[k], list(k)) for k in order)
