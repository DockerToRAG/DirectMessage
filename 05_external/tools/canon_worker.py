# -*- coding: utf-8 -*-
"""정규형 격자 (T1a · 선언된 병합만). 문서 하나를 재는 일꾼.

**원본을 바꾸지 않는다.** IR₀ 의 선언(`gridSpan`·`vMerge`·`gridBefore` …)을
그대로 두고 격자를 매번 다시 계산한다 (I3).
"""
from __future__ import annotations

import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import grid as _grid                          # noqa: E402
from word2md import ir0, parse                             # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402

FILL, VOID, LEFT, UP, OUT = "■", "□", "←", "↑", "·"


def _int(props, key):
    prop = props.get(key)
    if prop is None:
        return 0
    try:
        return int(prop.val or "0")
    except (TypeError, ValueError):
        return 0


def cell_text(cell) -> str:
    out = []
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    out.append(cell_text(inner))
        elif isinstance(block, ir0.Sdt):
            for inner in block.blocks:
                if isinstance(inner, ir0.Paragraph):
                    out.append(inner.text)
    return "".join(out)


def pictured(cell) -> bool:
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(i, (ir0.Drawing, ir0.Chart))
                   for i in block.inlines):
                return True
    return False


def span_of(cell) -> int:
    """가로 폭. `gridSpan` 과 옛 `hMerge` 를 둘 다 본다."""
    return max(int(cell.grid_span or 1), 1)


def h_merge(cell) -> str:
    """옛 방식. `restart` · `continue` · `""`."""
    prop = cell.props.get("tcPr/hMerge")
    if prop is None:
        return ""
    return prop.val or "continue"


def build(table):
    """기호 격자와 원점 지도. `(mark, origin, note)`."""
    width = len(table.grid)
    extent = 0
    for row in table.rows:
        extent = max(extent, _int(row.props, "trPr/gridBefore")
                     + sum(span_of(c) for c in row.cells)
                     + _int(row.props, "trPr/gridAfter"))
    note = []
    if width == 0:
        width = extent
        note.append("tblGrid 가 비어 실측 폭 %d 을 썼다" % extent)
    elif extent != width:
        note.append("tblGrid %d ≠ 실측 폭 %d" % (width, extent))
        width = max(width, extent)

    mark = [[None] * width for _ in table.rows]
    origin = [[None] * width for _ in table.rows]
    for r, row in enumerate(table.rows):
        before = _int(row.props, "trPr/gridBefore")
        after = _int(row.props, "trPr/gridAfter")
        for c in range(min(before, width)):
            mark[r][c] = OUT
        cursor = before
        prev_origin = None
        for cell in row.cells:
            wide = span_of(cell)
            kind = h_merge(cell)
            for step in range(wide):
                c = cursor + step
                if c >= width:
                    break
                if cell.v_merge == "continue" and r > 0:
                    mark[r][c] = UP
                    origin[r][c] = origin[r - 1][c]
                elif step > 0 or (kind == "continue" and prev_origin
                                  is not None):
                    mark[r][c] = LEFT
                    origin[r][c] = (prev_origin if step == 0
                                    else (r, cursor))
                else:
                    body = (cell_text(cell).strip() or pictured(cell)
                            or any(isinstance(b, ir0.Table)
                                   for b in cell.blocks))
                    mark[r][c] = FILL if body else VOID
                    origin[r][c] = (r, c)
            if kind != "continue" or prev_origin is None:
                prev_origin = origin[r][cursor] if cursor < width else None
            cursor += wide
        for c in range(max(0, width - after), width):
            if mark[r][c] is None:
                mark[r][c] = OUT
        # 남은 빈 칸 — 선언이 격자를 채우지 못한 자리
    bad = []
    for r in range(len(table.rows)):
        for c in range(width):
            if mark[r][c] is None:
                bad.append("r%dc%d 에 기호가 없다" % (r, c))
            elif mark[r][c] in (LEFT, UP) and origin[r][c] is None:
                bad.append("r%dc%d 의 %s 가 원점에 닿지 않는다"
                           % (r, c, mark[r][c]))
            elif mark[r][c] in (LEFT, UP):
                orow, ocol = origin[r][c]
                if mark[orow][ocol] not in (FILL, VOID):
                    bad.append("r%dc%d 의 원점 r%dc%d 가 원점이 아니다"
                               % (r, c, orow, ocol))
    return mark, origin, width, note, bad


def signature(mark_row, origin_row, width):
    """행 서명 — 같은 원점이 덮는 연속 칸을 폭으로 묶는다. `·` 도 한 구간."""
    out, run, key = [], 0, object()
    for c in range(width):
        here = ("out",) if mark_row[c] == OUT else origin_row[c]
        if run and here == key:
            run += 1
        else:
            if run:
                out.append(run)
            run, key = 1, here
    if run:
        out.append(run)
    return out


def edges(mark, origin, width, rows):
    """좌우 끝의 전폭 열 폭. 같은 원점이 남은 모든 행을 덮는 열 구간."""
    if not rows or width == 0:
        return 0, 0
    def side(left):
        column = 0 if left else width - 1
        base = origin[rows[0]][column]
        if base is None:
            return 0
        if any(origin[r][column] != base for r in rows):
            return 0
        got = 0
        order = range(width) if left else range(width - 1, -1, -1)
        for c in order:
            if all(origin[r][c] == base for r in rows):
                got += 1
            else:
                break
        return got
    return side(True), side(False)


def judge(table, mark, origin, width):
    """판별. 순서대로 적용하고 처음 걸린 분류를 붙인다."""
    rows = list(range(len(table.rows)))
    cols = list(range(width))
    head = tail = left = right = 0
    while True:
        if len(rows) <= 1 or _grid.width(table, rows) <= 1:
            return "퇴화", head, tail, left, right, None
        sigs = [signature([mark[r][c] for c in cols],
                          [origin[r][c] for c in cols], len(cols))
                for r in rows]
        full = [n for n, s in enumerate(sigs) if s == [len(cols)]]
        cut_head = 0
        while cut_head < len(rows) and cut_head in full:
            cut_head += 1
        cut_tail = 0
        while cut_tail < len(rows) - cut_head \
                and (len(rows) - 1 - cut_tail) in full:
            cut_tail += 1
        if cut_head or cut_tail:
            head += cut_head
            tail += cut_tail
            rows = rows[cut_head:len(rows) - cut_tail]
            continue
        got_left, got_right = edges(mark, origin, len(cols), rows)
        if cols and (got_left or got_right) and \
                got_left + got_right < len(cols):
            left += got_left
            right += got_right
            cols = cols[got_left:len(cols) - got_right]
            continue
        change = sum(1 for n in range(1, len(sigs)) if sigs[n] != sigs[n - 1])
        kind = "레코드 후보" if change <= 1 else "서식 후보"
        return kind, head, tail, left, right, change


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src)}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        mark, origin, width, note, bad = build(table)
        item = {"path": label.path, "d1": label.kind, "width": width,
                "rows": len(table.rows), "note": note, "bad": bad[:4],
                "grid": ["".join(line) for line in mark]}
        if not bad:
            kind, head, tail, left, right, change = judge(table, mark,
                                                          origin, width)
            item.update({"kind": kind, "head": head, "tail": tail,
                         "left": left, "right": right, "change": change})
            item["sigs"] = [signature(mark[r], origin[r], width)
                            for r in range(len(table.rows))]
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
