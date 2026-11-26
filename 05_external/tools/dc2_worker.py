# -*- coding: utf-8 -*-
"""DC-2 — 보정 셋을 넣고 다시 잰다. 측정 전용.

    python3 05_external/tools/dc2_worker.py <문서>

## 보정 1 — 숨은 병합의 내용 조건 (T1b-1 보정)

합칠 칸들 가운데 **내용이 있는 칸이 둘 이상이면 합치지 않는다.** 묶음의
서로 다른 **원점**이 원문 칸이므로 그 원점들의 내용을 센다. 선언된 병합만으로
된 묶음은 원점이 하나라 이 조건에 걸리지 않는다.

직사각형 조건과 **따로** 센다 — 어느 조건이 어느 묶음을 막았는지 보여야 한다.

## 보정 2 — 구간 단위 머리 판정의 기준 (DC-1 보정)

머리 후보는 구간마다 그 구간의 **맨 위**에서 찾고, 서식 대비의 기준이 되는
본문 행은 **표 전체에서 머리 후보가 아닌 본문 행**으로 한다.

`_g2_row(…, head=…)` 가 이미 그 모양이다 — `want` 를 머리로 고정하고
`rest = 표 전체의 본문 행 − want` 를 기준으로 쓴다. **판정 함수를 고치지
않는다.** 두 가지만 바깥에서 한다.

    ① 다른 구간의 머리 후보를 기준에서 뺀다. 순환을 피하려고 후보를
       **구간의 첫 행**으로 고정한다 (머리 행 수는 판정이 정하므로, 그것을
       기준에 쓰면 닭이 먼저냐가 된다)
    ② 머리 행 수를 바깥에서 넓혀 본다 — `head=seg[:1]`, `seg[:2]` … 가운데
       참을 주는 가장 큰 것. `_g2_row` 가 `head` 없이 하는 `best` 탐색과
       같은 모양이다

DC-1 은 `roles` 를 **그 구간만 `body`** 로 두어, 기준이 구간 안의 행이었다.

## 보정 3 — 띠 제목

본문 구간 **바로 위**의 띠(전폭 행)의 글자를 그 구간의 제목으로 적는다.
"""
from __future__ import annotations

import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                         # noqa: E402
from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import blayer                                               # noqa: E402
import dc1_worker as D                                      # noqa: E402
import header_worker as HW                                  # noqa: E402
import hidden_worker as H                                   # noqa: E402
import t1b1_worker as T                                     # noqa: E402


def merge2(table, mark, origin, width, rows, hide_v, hide_h, content=True):
    """숨은 병합을 접는다. `content` 가 참이면 **내용 조건**을 더한다.

    `(mark, origin, ⇠수, ⇡수, 직사각형으로 막힌 묶음, 내용으로 막힌 묶음)`.
    """
    bag = H.Union()
    for r in range(rows):
        for c in range(width):
            if mark[r][c] != _canon.OUT and origin[r][c] is not None:
                bag.join((r, c), origin[r][c])
    for r, c in sorted(hide_v):
        bag.join((r, c), (r, c - 1))
    for r, c in sorted(hide_h):
        bag.join((r, c), (r - 1, c))

    group = {}
    for r in range(rows):
        for c in range(width):
            if mark[r][c] == _canon.OUT or origin[r][c] is None:
                continue
            group.setdefault(bag.find((r, c)), []).append((r, c))

    def filled_at(base):
        _index, cell = blayer.tc_at(table, base)
        return cell is not None and _canon.filled(cell)

    good, boxy, heavy = {}, [], []
    for key, cells in sorted(group.items()):
        lo_r = min(x[0] for x in cells)
        hi_r = max(x[0] for x in cells)
        lo_c = min(x[1] for x in cells)
        hi_c = max(x[1] for x in cells)
        area = (hi_r - lo_r + 1) * (hi_c - lo_c + 1)
        if area != len(cells) or len(set(cells)) != len(cells):
            boxy.append((key, sorted(cells)))
            continue
        bases = sorted({origin[r][c] for r, c in cells})
        got = [b for b in bases if filled_at(b)]
        if content and len(got) >= 2:
            heavy.append((key, sorted(cells), len(got),
                          [HW.cell_text(blayer.tc_at(table, b)[1]).strip()[:28]
                           for b in got[:4]]))
            continue
        good[key] = (lo_r, lo_c, set(cells))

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
            if mark[r][c] in (_canon.LEFT, _canon.UP):
                continue
            if (r, c) in keep_v:
                new_mark[r][c] = H.HIDE_H
            elif (r, c) in keep_h:
                new_mark[r][c] = H.HIDE_V
            else:
                new_mark[r][c] = H.HIDE_H if c > lo_c else H.HIDE_V
    return new_mark, new_origin, len(keep_v), len(keep_h), boxy, heavy


def g2_wide(table, roles, style, band_off, head):
    """**민감도용 변형.** 제안이 아니다.

    `_g2_row(head=…)` 는 기준을 `rest[0]` **한 행**의 칸으로만 센다. 보정 2 의
    글자는 "표 전체에서 머리 후보가 아닌 본문 행" 이므로, 집계를 **그 행들
    전부**로 넓히면 값이 어떻게 달라지는지 잰다. 조건식은 `_g2_row` 와 같다.
    """
    body = [i for i, r in enumerate(roles) if r == "body"]
    want = [i for i in head if i in body]
    rest = [i for i in body if i not in set(want)]
    if not want or not rest:
        return (0, "머리 또는 본문이 비었다")

    def vec(index):
        return [HW.vector(c, table, style, index, roles, band_off)
                for c in table.rows[index].cells if HW.filled(c)]
    for index in want:
        here = vec(index)
        if len(here) < 2 or len(set(here)) != 1:
            return (0, "머리 행 안에서 f 가 다르거나 칸이 2개 미만")
    under = [v for i in rest for v in vec(i)]
    if not under:
        return (0, "기준 행에 내용이 없다")
    tally = collections.Counter(under)
    top = max(tally.values())
    base = next(v for v in under if tally[v] == top)
    if all(vec(i)[0] != base for i in want):
        return (len(want), "서식 대비 %d행 (표 전체 집계)" % len(want))
    return (0, "머리와 본문의 f 가 같다")


def seg_grade(table, roles_all, segs, index, style, band_off):
    """보정 2 의 구간 단위 머리 판정. 판정 함수를 고치지 않는다."""
    seg = segs[index]
    others = {s[0] for n, s in enumerate(segs) if n != index}
    base = list(roles_all)
    for r in others:
        if r < len(base):
            base[r] = "full"
    base = tuple(base)
    only = ["full"] * len(roles_all)
    for r in seg:
        only[r] = "body"
    one = HW._g1_row(table, tuple(only), style)
    best = (0, "침묵")
    for size in range(1, len(seg) + 1):
        got = HW._g2_row(table, base, style, band_off, head=seg[:size])
        if got[0]:
            best = got
    three = HW._g3_row(table, base, head=seg[:1])
    wide = (0, "침묵")
    for size in range(1, len(seg) + 1):
        got = g2_wide(table, base, style, band_off, seg[:size])
        if got[0]:
            wide = got
    out_wide = 4
    for grade, (count, _why) in ((1, one), (2, wide), (3, three)):
        if count:
            out_wide = grade
            break
    for grade, (count, why) in ((1, one), (2, best), (3, three)):
        if count:
            rows_n = count if grade != 3 else 1
            cg, cwhy = HW.grade_col(table, tuple(only), style, band_off,
                                    rows_n)
            return {"row": grade, "head_rows": rows_n, "why": why,
                    "col": cg, "col_why": cwhy, "wide": out_wide,
                    "wide_why": wide[1]}
    cg, cwhy = HW.grade_col(table, tuple(only), style, band_off, 0)
    return {"row": 4, "head_rows": 0, "why": "침묵", "col": cg,
            "col_why": cwhy, "wide": out_wide, "wide_why": wide[1]}


def band_title(table, bands, seg):
    """구간 **바로 위**의 띠의 글자."""
    above = [one for one in bands if one[-1] < seg[0]]
    if not above:
        return None
    one = above[-1]
    text = []
    for r in one:
        for cell in table.rows[r].cells:
            got = HW.cell_text(cell).strip()
            if got:
                text.append(got)
    return {"rows": one, "text": " ".join(text)[:80]}


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sheet = blayer.styles(src)
    style = HW.styles_map(src)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        layer = blayer.Layer(table, sheet, mode="or")
        hide_v, hide_h, _lines = T.hidden(layer)
        width, rows = layer.width, layer.rows
        band_off = bool(HW.look(table).get("noHBand"))
        roles_all = tuple(label.roles or ())
        item = {"path": label.path, "d1": label.kind, "canon": label.canon,
                "rows": rows, "width": width}
        for name, use in (("plain", False), ("fixed", True)):
            mark, origin, hv, hh, boxy, heavy = merge2(
                table, layer.mark, layer.origin, width, rows,
                hide_v, hide_h, content=use)
            shape = H.classify(table, mark, origin, width)
            full = set(shape["full"])
            blank = set(shape["blank"])
            body = set(shape["body"])
            edge = set(shape.get("edge", list(range(rows))))
            keep = [r for r in range(rows) if r not in edge]
            bands = D.bands(keep, full, blank)
            cuts = {r for one in bands for r in one}
            segs = D.pieces(keep, cuts)
            out = []
            for index, seg in enumerate(segs):
                marks, sigs = D.sig_of(mark, origin, width, seg)
                inner = [n for n, r in enumerate(seg) if r in body]
                seq = [sigs[n] for n in inner]
                cprime = sum(1 for n in range(1, len(seq))
                             if seq[n] != seq[n - 1])
                seen, repeat = {}, False
                for value, _n in _canon._runs(seq):
                    seen[value] = seen.get(value, 0) + 1
                    if seen[value] >= 2:
                        repeat = True
                srole = ["full"] * rows
                for r in seg:
                    srole[r] = "body"
                old = {}
                rg, rn, rwhy = HW.grade_row(table, tuple(srole), style,
                                            band_off)
                old = {"row": rg, "head_rows": rn, "why": rwhy}
                new = (seg_grade(table, roles_all, segs, index, style,
                                 band_off)
                       if len(roles_all) == rows else dict(old, col=4,
                                                           col_why=""))
                out.append({
                    "rows": seg, "n": len(seg),
                    "logical": max(0, len(marks) - 1),
                    "cprime": cprime, "repeat": repeat,
                    "kind": ("레코드 후보" if (cprime <= 1 or repeat)
                             else "서식 후보"),
                    "grade_old": old, "grade": new,
                    "col_cut": D.col_cut(mark, origin, width, seg),
                    "title": band_title(table, bands, seg),
                })
            item[name] = {
                "hv": hv, "hh": hh, "boxy": len(boxy), "heavy": len(heavy),
                "heavy_at": [[str(k), v, n, txt]
                             for k, v, n, txt in heavy[:3]],
                "edge": sorted(edge), "bands": bands,
                "blank": sorted(blank), "full": sorted(full),
                "segs": out,
                "grid": ["".join(line) for line in mark],
            }
            if rows * (width + 1) <= 420:
                item[name]["picture"] = layer.picture(
                    ["".join(line) for line in mark])
        if len(roles_all) == rows:
            rg, rn, rwhy = HW.grade_row(table, roles_all, style, band_off)
            cg, cwhy = HW.grade_col(table, roles_all, style, band_off, rn)
            item["table_grade"] = {"row": rg, "head_rows": rn, "why": rwhy,
                                   "col": cg, "col_why": cwhy}
        else:
            item["table_grade"] = None
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
