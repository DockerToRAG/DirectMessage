# -*- coding: utf-8 -*-
"""T1b-1 — 숨은 병합 판정. **T1b-0 의 테두리 층 위에서** 한다. 측정 전용.

    python3 05_external/tools/t1b1_worker.py <문서>

## 정의

    숨은 병합   한 구간이 `없음` 이고, **같은 격자선의 다른 구간** 가운데
                `선` 이 하나라도 있다
    `병합 안쪽` 은 숨은 병합이 **아니다** — 구간 자체가 없다
    격자선 전체가 `없음` 이면 정보가 없으므로 병합으로 보지 않는다

T1b 1판과 달라진 자리 — 그때는 `border_worker` 로 **칸의 변**을 직접 읽었고,
이제 `blayer` 의 **구간 값**을 읽는다. `병합 안쪽` 이 값으로 들어오므로
"선언된 병합은 건너뛴다" 가 구조로 보장된다.

**바깥 테두리는 칸 사이가 아니다** — `H(0, ·)`·`H(n, ·)`·`V(·, 0)`·`V(·, m)`
은 숨은 병합의 대상이 아니다.

합친 영역이 직사각형이 아니면 **그 묶음의 숨은 병합을 전부 되돌린다.**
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
import hidden_worker as H                                   # noqa: E402

PICTURE = 420


def hidden(layer):
    """`(세로 숨은 구간, 가로 숨은 구간, 격자선 통계)`."""
    hide_v, hide_h, lines = set(), set(), []
    for c in range(1, layer.width):
        seg = {r: layer.V[(r, c)][0] for r in range(layer.rows)
               if layer.V[(r, c)][0] != blayer.INSIDE}
        if not seg or blayer.LINE not in seg.values():
            continue
        gone = {r for r, v in seg.items() if v == blayer.NONE}
        lines.append(["세로", c, len(seg), len(seg) - len(gone)])
        hide_v |= {(r, c) for r in gone}
    for r in range(1, layer.rows):
        seg = {c: layer.H[(r, c)][0] for c in range(layer.width)
               if layer.H[(r, c)][0] != blayer.INSIDE}
        if not seg or blayer.LINE not in seg.values():
            continue
        gone = {c for c, v in seg.items() if v == blayer.NONE}
        lines.append(["가로", r, len(seg), len(seg) - len(gone)])
        hide_h |= {(r, c) for c in gone}
    return hide_v, hide_h, lines


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sheet = blayer.styles(src)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        item = {"path": label.path, "d1": label.kind, "canon": label.canon}
        for mode in ("or", "and"):
            layer = blayer.Layer(table, sheet, mode=mode)
            hide_v, hide_h, lines = hidden(layer)
            new_mark, new_origin, got_v, got_h, reverted = H.merge(
                layer.mark, layer.origin, layer.width, layer.rows,
                hide_v, hide_h)
            after = H.classify(table, new_mark, new_origin, layer.width)
            block = {
                "rows": layer.rows, "width": layer.width,
                "lines": lines, "clash": layer.clash,
                "raw_hv": len(hide_v), "raw_hh": len(hide_h),
                "hv": got_v, "hh": got_h,
                "reverted": [[str(k), v] for k, v in reverted],
                "after": after,
                "segs": dict(collections.Counter(
                    v[0] for v in list(layer.H.values())
                    + list(layer.V.values()))),
            }
            if layer.rows * (layer.width + 1) <= PICTURE:
                block["picture"] = layer.picture(
                    ["".join(line) for line in new_mark])
            if mode == "or":
                item["before"] = H.classify(table, layer.mark, layer.origin,
                                            layer.width)
                if layer.rows * (layer.width + 1) <= PICTURE:
                    item["picture_before"] = layer.picture()
            item[mode] = block
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
