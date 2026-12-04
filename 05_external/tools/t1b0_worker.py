# -*- coding: utf-8 -*-
"""T1b-0 — 크기 · 대응표 · 여백 · 테두리 층. 측정 전용. 일꾼이다.

    python3 05_external/tools/t1b0_worker.py <문서>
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
from word2md import grid as _grid                           # noqa: E402
from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import blayer                                               # noqa: E402
import border_worker as B                                   # noqa: E402

PICTURE = 420        # 칸 수가 이보다 크면 그림을 담지 않는다 (JSON 무게)


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sheet = blayer.styles(src)
    old, _cond = B.style_borders(src)        # L-1 의 합성 (조건부 없음)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        layer = blayer.Layer(table, sheet, mode="or")
        tight = blayer.Layer(table, sheet, mode="and")
        shape = _canon.analyze(table)
        body = [n for n, role in enumerate(label.roles) if role == "body"]
        mapped, bad = layer.mapping()
        base_mar, odd = layer.margins()
        segs = list(layer.H.items()) + list(layer.V.items())
        tally = collections.Counter(v[0] for _k, v in segs)
        where = collections.Counter(v[1] for _k, v in segs
                                    if v[0] == blayer.LINE)
        kinds = collections.Counter(v[2] for _k, v in segs
                                    if v[0] == blayer.LINE and v[2])
        vals = collections.Counter(v[3]["val"] for _k, v in segs
                                   if v[0] == blayer.LINE)
        item = {
            "path": label.path, "d1": label.kind, "canon": label.canon,
            # 1. 크기
            "n": len(table.rows), "m": len(table.grid),
            "width": layer.width, "logical": _grid.width(table),
            "body_rows": len(body), "edge": list(shape.edge),
            "note": list(layer.note),
            # 2. 대응표
            "tc": len(mapped), "map_bad": bad[:4], "map_bad_n": len(bad),
            # 3. 여백
            "before": [_canon._int(r.props, "trPr/gridBefore")
                       for r in table.rows],
            "after": [_canon._int(r.props, "trPr/gridAfter")
                      for r in table.rows],
            "cell_mar": base_mar, "odd_mar": odd,
            "spacing": layer.spacing,
            # 4. 테두리 층
            "segs": dict(tally), "layers": dict(where),
            "cond_kinds": dict(kinds), "vals": dict(vals),
            "cond_seen": sorted(layer.cond.keys()),
            "look": layer.flag,
            "clash": layer.clash, "clash_and": tight.clash,
            "line_or": tally.get(blayer.LINE, 0),
            "line_and": collections.Counter(
                v[0] for _k, v in list(tight.H.items())
                + list(tight.V.items())).get(blayer.LINE, 0),
            # L-1 대조
            "l1_visible": B.effective(table, old)[0],
            "grid": ["".join(line) for line in layer.mark],
        }
        if layer.rows * (layer.width + 1) <= PICTURE:
            item["picture"] = layer.picture()
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
