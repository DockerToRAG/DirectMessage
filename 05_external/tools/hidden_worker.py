# -*- coding: utf-8 -*-
"""T1b — **선 기준 숨은 병합**. 측정 전용. L-1 의 실효 테두리를 재사용한다.

    python3 05_external/tools/hidden_worker.py <문서>

## 명세에 칸 사이 경계의 충돌 규칙이 **없다**

`01_requirements.md` RQ-RD-06 이 정하는 것은 **층 합성**이다 — ① 표 스타일의
`tblBorders`(`basedOn` 체인) → ② 표가 직접 쓴 `tblBorders` → ③ 칸의
`tcBorders`, 그리고 `nil` 과 `none` 을 같게 본다. 한 경계를 **맞댄 두 칸이
서로 다르게** 선언했을 때 누가 이기는지는 어디에도 없다.

AGENTS.md §5 가 "명세에 없으면 임의로 정하지 말고 보고한다" 고 한다. 그래서
두 해석을 **둘 다** 재고 차이를 낸다.

    OR    한쪽이라도 선을 선언하면 선이 있다   (기본으로 보고한다)
    AND   둘 다 선을 선언해야 선이 있다

## 경계와 격자선

내부 경계만 본다. 표의 바깥 테두리는 칸 사이가 아니다.

    세로 경계 (r, c)   r 행에서 c-1 열과 c 열 사이.  밑값은 `insideV`
                       왼 칸의 `right` · 오른 칸의 `left` 가 덮는다
    가로 경계 (r, c)   c 열에서 r-1 행과 r 행 사이.  밑값은 `insideH`
                       위 칸의 `bottom` · 아래 칸의 `top` 이 덮는다

**이미 선언된 병합은 건너뛴다** — 두 쪽의 원점이 같으면 `←`·`↑` 가 이미 그
사실을 적고 있다. `·`(행 밖 칸)이 한쪽이면 그 행에서는 경계가 아니다.

## 숨은 병합

같은 격자선의 **다른 구간에는 선이 있는데 이 구간에만 없으면** 숨은 병합이다.
격자선 전체에 선이 없으면 **정보가 없으므로** 병합으로 보지 않는다.

    ⇠  세로 경계가 숨었다 — 왼쪽 칸에 이어진다
    ⇡  가로 경계가 숨었다 — 위쪽 칸에 이어진다

**합친 영역이 직사각형이 아니면 합치지 않는다.** 묶음마다 외접 사각형의
칸 수와 묶음의 칸 수를 견주어 확인하고, 어긋나면 그 묶음의 숨은 병합을
**전부 되돌린다** (선언된 병합은 그대로 둔다).
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                         # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
from word2md import parse                                   # noqa: E402
import border_worker as B                                   # noqa: E402

HIDE_H, HIDE_V = "⇠", "⇡"       # ⇠ 가로 · ⇡ 세로
OUT, FILL, VOID, LEFT, UP = (_canon.OUT, _canon.FILL, _canon.VOID,
                             _canon.LEFT, _canon.UP)


def sides(table, styles):
    """원점 칸마다의 실효 변 — `{(r, c): {변: val}}` 과 밑값 둘."""
    base = dict(styles.get(table.style.ident, {}))
    base.update(B._edges_prop(table.props, "tblPr/tblBorders"))
    cells = {}
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            cells[(r, c)] = B._edges_prop(cell.props, "tcPr/tcBorders")
    return base, cells


def _declared(table, origin, key):
    """원점 `(r, col)` 의 칸이 그 변을 직접 선언했는가 → `val` 또는 `None`.

    원점은 격자 좌표이고 `tcBorders` 는 **원문 칸**에 있다. 그래서 그 행의
    몇 번째 `w:tc` 인지 되찾는다.
    """
    r, column = origin
    before = _canon._int(table.rows[r].props, "trPr/gridBefore")
    cursor = before
    for index, cell in enumerate(table.rows[r].cells):
        wide = max(cell.grid_span, 1)
        if cursor <= column < cursor + wide:
            got = B._edges_prop(cell.props, "tcPr/tcBorders")
            return got.get(key)
        cursor += wide
    return None


def resolve(one, two, base, mode):
    """두 선언과 밑값에서 선의 유무. `mode` 는 `or` 또는 `and`."""
    said = [x for x in (one, two) if x is not None]
    if not said:
        return base not in B.BLANK if base is not None else False
    shown = [x not in B.BLANK for x in said]
    if len(shown) == 1:
        return shown[0]
    return any(shown) if mode == "or" else all(shown)


def boundaries(table, origin, mark, width, base, mode):
    """`(세로, 가로, 충돌 수)`. 값은 `{(r, c): bool}` 이고 경계만 담는다."""
    inside_v = base.get("insideV")
    inside_h = base.get("insideH")
    vert, horz, clash = {}, {}, 0
    for r in range(len(table.rows)):
        for c in range(1, width):
            if mark[r][c] == OUT or mark[r][c - 1] == OUT:
                continue
            left, right = origin[r][c - 1], origin[r][c]
            if left is None or right is None or left == right:
                continue
            one = _declared(table, left, "right")
            two = _declared(table, right, "left")
            if one is not None and two is not None \
                    and (one in B.BLANK) != (two in B.BLANK):
                clash += 1
            vert[(r, c)] = resolve(one, two, inside_v, mode)
    for r in range(1, len(table.rows)):
        for c in range(width):
            if mark[r][c] == OUT or mark[r - 1][c] == OUT:
                continue
            up, down = origin[r - 1][c], origin[r][c]
            if up is None or down is None or up == down:
                continue
            one = _declared(table, up, "bottom")
            two = _declared(table, down, "top")
            if one is not None and two is not None \
                    and (one in B.BLANK) != (two in B.BLANK):
                clash += 1
            horz[(r, c)] = resolve(one, two, inside_h, mode)
    return vert, horz, clash


def hidden(vert, horz, width, rows):
    """격자선마다 보고 숨은 구간을 낸다. 전체가 선 없으면 **아니다**."""
    hide_v, hide_h, lines = set(), set(), []
    for c in range(1, width):
        seg = {r: vert[(r, c)] for r in range(rows) if (r, c) in vert}
        if not seg or not any(seg.values()):
            continue
        lines.append(("세로", c, len(seg), sum(1 for x in seg.values() if x)))
        hide_v |= {(r, c) for r, got in seg.items() if not got}
    for r in range(1, rows):
        seg = {c: horz[(r, c)] for c in range(width) if (r, c) in horz}
        if not seg or not any(seg.values()):
            continue
        lines.append(("가로", r, len(seg), sum(1 for x in seg.values() if x)))
        hide_h |= {(r, c) for c, got in seg.items() if not got}
    return hide_v, hide_h, lines


class Union:
    def __init__(self):
        self.up = {}

    def find(self, key):
        self.up.setdefault(key, key)
        while self.up[key] != key:
            self.up[key] = self.up[self.up[key]]
            key = self.up[key]
        return key

    def join(self, one, two):
        a, b = self.find(one), self.find(two)
        if a != b:
            self.up[max(a, b)] = min(a, b)


def merge(mark, origin, width, rows, hide_v, hide_h):
    """숨은 병합을 접어 새 `(mark, origin)` 과 (⇠수, ⇡수, 되돌린 묶음)."""
    bag = Union()
    for r in range(rows):
        for c in range(width):
            if mark[r][c] != OUT and origin[r][c] is not None:
                bag.join((r, c), origin[r][c])
    for r, c in sorted(hide_v):
        bag.join((r, c), (r, c - 1))
    for r, c in sorted(hide_h):
        bag.join((r, c), (r - 1, c))

    group = {}
    for r in range(rows):
        for c in range(width):
            if mark[r][c] == OUT or origin[r][c] is None:
                continue
            group.setdefault(bag.find((r, c)), []).append((r, c))

    reverted = []
    good = {}
    for key, cells in sorted(group.items()):
        lo_r = min(x[0] for x in cells)
        hi_r = max(x[0] for x in cells)
        lo_c = min(x[1] for x in cells)
        hi_c = max(x[1] for x in cells)
        area = (hi_r - lo_r + 1) * (hi_c - lo_c + 1)
        if area == len(cells) and len(set(cells)) == len(cells):
            good[key] = (lo_r, lo_c, set(cells))
        else:
            reverted.append((key, sorted(cells)))

    keep_v = {x for x in hide_v if bag.find(x) in good}
    keep_h = {x for x in hide_h if bag.find(x) in good}
    new_mark = [list(line) for line in mark]
    new_origin = [list(line) for line in origin]
    for key, (lo_r, lo_c, cells) in sorted(good.items()):
        if len(cells) == 1:
            continue
        for r, c in sorted(cells):
            new_origin[r][c] = (lo_r, lo_c)
            if (r, c) == (lo_r, lo_c):
                continue
            if mark[r][c] in (LEFT, UP):
                continue                       # 선언된 병합은 그대로 둔다
            if (r, c) in keep_v:
                new_mark[r][c] = HIDE_H
            elif (r, c) in keep_h:
                new_mark[r][c] = HIDE_V
            else:
                new_mark[r][c] = HIDE_H if c > lo_c else HIDE_V
    return new_mark, new_origin, len(keep_v), len(keep_h), reverted


def classify(table, mark, origin, width):
    """`canon` 의 판별을 **주어진 격자 위에서** 다시 한다."""
    marks = _canon.bounds(mark, origin, width)
    rows = list(range(len(table.rows)))
    sigs = [_canon.signature(mark[r], origin[r], marks) for r in rows]
    full = [r for r in rows if _canon.is_full(mark[r], origin[r], width)]
    blank = [r for r in rows if _canon.is_blank(table, r)]
    body = [r for r in rows if r not in set(full) and r not in set(blank)]
    out = {"logical": max(0, len(marks) - 1), "full": full, "blank": blank,
           "body": body, "sigs": [list(x) for x in sigs],
           "grid": ["".join(line) for line in mark]}
    if not body or len(rows) <= 1:
        out.update(kind="퇴화", edge=rows, cprime=None, repeat=None)
        return out
    keep = list(range(body[0], body[-1] + 1))
    out["edge"] = [r for r in rows if r not in set(keep)]
    inner = [r for r in keep if r in set(body)]
    seq = [sigs[r] for r in inner]
    cprime = sum(1 for n in range(1, len(seq)) if seq[n] != seq[n - 1])
    seen, repeat = {}, False
    for value, _count in _canon._runs(seq):
        seen[value] = seen.get(value, 0) + 1
        if seen[value] >= 2:
            repeat = True
    out.update(kind="레코드 후보" if (cprime <= 1 or repeat) else "서식 후보",
               cprime=cprime, repeat=repeat)
    return out


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    styles, _cond = B.style_borders(src)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        mark, origin, width, note = _canon.build(table)
        bad = _canon.check(mark, origin, width)
        rows = len(table.rows)
        base, _cells = sides(table, styles)
        item = {"path": label.path, "d1": label.kind, "canon": label.canon,
                "rows": rows, "width": width, "bad": list(bad[:2]),
                "note": list(note),
                "before": classify(table, mark, origin, width)}
        for mode in ("or", "and"):
            vert, horz, clash = boundaries(table, origin, mark, width,
                                           base, mode)
            hide_v, hide_h, lines = hidden(vert, horz, width, rows)
            new_mark, new_origin, got_v, got_h, reverted = merge(
                mark, origin, width, rows, hide_v, hide_h)
            item[mode] = {
                "clash": clash, "lines": lines,
                "hv": got_v, "hh": got_h,
                "raw_hv": len(hide_v), "raw_hh": len(hide_h),
                "reverted": [[k, v] for k, v in reverted],
                "after": classify(table, new_mark, new_origin, width),
            }
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
