# -*- coding: utf-8 -*-
"""DC-3 — 기준 넷 비교 · 표 단위 최빈 · 띠의 제목 행. 측정 전용.

    python3 05_external/tools/dc3_worker.py <문서>

## 서식 대비의 기준 — 넷을 **나란히** 낸다

`_g2_row` 의 조건식은 셋 다 같다. 다른 것은 **기준 벡터 `base` 를 어디서
얻는가**뿐이다. 머리 행의 균일 조건과 마지막 비교(`머리 ≠ base`)는 그대로다.

| 이름 | `base` 를 얻는 방법 |
|---|---|
| `rest0` | **기준 행 가운데 첫 행**의 칸들을 세어 최빈 (= `70389ae` 원본) |
| `wide` | 기준 행 **전부의 칸**을 한 자루에 넣고 세어 최빈 (**칸 단위 최빈**) |
| `mode` | 기준 행마다 **그 행의 최빈 칸 벡터**를 뽑고, 그 **행 벡터들**을 세어
           최빈 (**행 단위 최빈**) |

`wide` 와 `mode` 의 차이는 **집계 단위**다. 칸이 많은 행 하나가 `wide` 를
끌고 갈 수 있고, `mode` 는 행마다 한 표씩 준다. DC-2 에서 "표 전체 집계" 라고
적은 것이 `wide` 다.

## 띠의 제목 행

여러 행으로 된 띠에서는, **같은 표의 한 행짜리 띠들과 서식이 같은 행**을
제목 행으로 본다. 구간에는 바로 위 띠의 **가장 가까운** 제목 행을 붙인다.
한 행짜리 띠가 없으면 띠의 **첫 행**을 쓴다.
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
import dc2_worker as D2                                     # noqa: E402
import header_worker as HW                                  # noqa: E402
import hidden_worker as H                                   # noqa: E402
import t1b1_worker as T                                     # noqa: E402


def cells_of(table, roles, style, band_off, index):
    return [HW.vector(c, table, style, index, roles, band_off)
            for c in table.rows[index].cells if HW.filled(c)]


def top_of(seq):
    """최빈. 같은 수면 **먼저 나온 것**을 쓴다 (`_g2_row` 와 같은 규약)."""
    if not seq:
        return None
    tally = collections.Counter(seq)
    best = max(tally.values())
    return next(v for v in seq if tally[v] == best)


def row_mode(table, roles, style, band_off, rows):
    """행 단위 최빈 — 행마다 최빈 칸 벡터를 뽑고 그것들을 센다."""
    got = []
    for index in rows:
        here = top_of(cells_of(table, roles, style, band_off, index))
        if here is not None:
            got.append(here)
    return top_of(got)


def g2_base(table, roles, style, band_off, head, how):
    """`_g2_row` 의 조건식에 기준만 갈아 끼운다. `how` ∈ rest0·wide·mode."""
    body = [i for i, r in enumerate(roles) if r == "body"]
    want = [i for i in head if i in body]
    rest = [i for i in body if i not in set(want)]
    if not want or not rest:
        return (0, "머리 또는 본문이 비었다")
    for index in want:
        here = cells_of(table, roles, style, band_off, index)
        if len(here) < 2 or len(set(here)) != 1:
            return (0, "머리 행 안에서 f 가 다르거나 칸이 2개 미만")
    if how == "rest0":
        base = top_of(cells_of(table, roles, style, band_off, rest[0]))
    elif how == "wide":
        base = top_of([v for i in rest
                       for v in cells_of(table, roles, style, band_off, i)])
    else:
        base = row_mode(table, roles, style, band_off, rest)
    if base is None:
        return (0, "기준 행에 내용이 없다")
    if all(cells_of(table, roles, style, band_off, i)[0] != base
           for i in want):
        return (len(want), "서식 대비 %d행 (%s 기준)" % (len(want), how))
    return (0, "머리와 본문의 f 가 같다")


def search(table, roles, style, band_off, how, limit=None):
    """머리 행 수를 넓혀 참을 주는 **가장 큰** 것. `_g2_row` 의 `best` 와 같다."""
    body = [i for i, r in enumerate(roles) if r == "body"]
    want = limit if limit is not None else body
    best = (0, "침묵")
    for size in range(1, len(want) + 1):
        got = g2_base(table, roles, style, band_off, want[:size], how)
        if got[0]:
            best = got
    return best


def grade_with(table, roles, style, band_off, how, limit=None):
    """등급 1·2·3 을 그 기준으로. `_g1_row`·`_g3_row` 는 그대로 쓴다."""
    head_rows = limit if limit is not None else None
    one = HW._g1_row(table, roles, style)
    two = search(table, roles, style, band_off, how, limit)
    three = (HW._g3_row(table, roles, head=limit[:1]) if limit
             else HW._g3_row(table, roles))
    del head_rows
    for grade, (count, why) in ((1, one), (2, two), (3, three)):
        if count:
            return {"row": grade, "head_rows": count if grade != 3 else 1,
                    "why": why}
    return {"row": 4, "head_rows": 0, "why": "침묵"}


def title_rows(table, bands, style, roles, band_off):
    """띠마다 제목 행. 한 행짜리 띠의 서식을 **본보기**로 쓴다."""
    solo = [one[0] for one in bands if len(one) == 1]
    shape = {top_of(cells_of(table, roles, style, band_off, r))
             for r in solo}
    shape.discard(None)
    out = {}
    for one in bands:
        if len(one) == 1:
            out[one[-1]] = {"row": one[0], "why": "한 행짜리 띠"}
            continue
        hit = [r for r in one
               if top_of(cells_of(table, roles, style, band_off, r))
               in shape]
        if hit:
            out[one[-1]] = {"row": hit[-1],
                            "why": "한 행짜리 띠와 서식이 같은 행 %s" % hit}
        else:
            out[one[-1]] = {"row": one[0],
                            "why": "한 행짜리 띠가 없다 → 띠의 첫 행"}
    return out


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
        mark, origin, hv, hh, boxy, heavy = D2.merge2(
            table, layer.mark, layer.origin, width, rows,
            hide_v, hide_h, content=True)
        shape = H.classify(table, mark, origin, width)
        full = set(shape["full"])
        blank = set(shape["blank"])
        body = set(shape["body"])
        edge = set(shape.get("edge", list(range(rows))))
        keep = [r for r in range(rows) if r not in edge]
        bands = D.bands(keep, full, blank)
        cuts = {r for one in bands for r in one}
        segs = D.pieces(keep, cuts)
        heads = (title_rows(table, bands, style, roles_all, band_off)
                 if len(roles_all) == rows else {})
        item = {"path": label.path, "d1": label.kind, "canon": label.canon,
                "rows": rows, "width": width, "hv": hv, "hh": hh,
                "edge": sorted(edge), "bands": bands,
                "blank": sorted(blank), "segs": []}
        if len(roles_all) == rows:
            rg, rn, rwhy = HW.grade_row(table, roles_all, style, band_off)
            item["table_grade"] = {"row": rg, "head_rows": rn, "why": rwhy}
            item["table_mode"] = grade_with(table, roles_all, style,
                                            band_off, "mode")
            item["table_wide"] = grade_with(table, roles_all, style,
                                            band_off, "wide")
        else:
            item["table_grade"] = item["table_mode"] = None
            item["table_wide"] = None
        for index, seg in enumerate(segs):
            marks, sigs = D.sig_of(mark, origin, width, seg)
            inner = [n for n, r in enumerate(seg) if r in body]
            seq = [sigs[n] for n in inner]
            cprime = sum(1 for n in range(1, len(seq))
                         if seq[n] != seq[n - 1])
            srole = ["full"] * rows
            for r in seg:
                srole[r] = "body"
            old = HW.grade_row(table, tuple(srole), style, band_off)
            base = list(roles_all) if len(roles_all) == rows else None
            each = {}
            if base is not None:
                for n, other in enumerate(segs):
                    if n != index:
                        base[other[0]] = "full"
                for how in ("rest0", "wide", "mode"):
                    each[how] = grade_with(table, tuple(base), style,
                                           band_off, how, limit=seg)
            above = [one for one in bands if one[-1] < seg[0]]
            title = None
            if above:
                band = above[-1]
                pick = heads.get(band[-1])
                row = pick["row"] if pick else band[0]
                title = {"band": band, "row": row,
                         "why": (pick or {}).get("why", ""),
                         "text": " ".join(
                             HW.cell_text(c).strip()
                             for c in table.rows[row].cells).strip()[:120]}
            item["segs"].append({
                "rows": seg, "n": len(seg), "cprime": cprime,
                "grade_old": {"row": old[0], "head_rows": old[1]},
                "each": each, "title": title,
            })
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
