# -*- coding: utf-8 -*-
"""Q-47 — **표 라벨을 표마다 한 줄로** 찍는다. 전후 대조용 (F-44).

    python3 05_external/tools/q47_cols.py [경로...]

경로를 주지 않으면 `05_external/results/Q22_paths.txt` 를 읽는다. 목록
파일에서 읽는 이유는 **코퍼스에 공백이 든 파일명이 있어서**다.

## 무엇을 재는가

`q45_cols.py` 는 **두 폭이 다른 표**를 셌다. 이 도구는 거기서 한 걸음 더
가서 **표마다의 라벨과 그 근거**를 찍는다 — 열 좌표를 셀 색인으로 쓰는
자리를 격자로 모을 때 **라벨이 달라지는 표**를 이름으로 집어내려는 것이다.

    셀 색인 폭    max(len(row.cells))      선언만 센다
    격자 폭       canon.build 의 width     gridSpan·gridBefore·gridAfter 를 넣는다

출력은 문서·표 경로로 정렬해 결정적이다. 같은 명령을 변경 전후에 돌려
`diff` 로 견준다. **이 도구는 제품을 고치지 않는다.**
"""

from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon, parse                            # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
from word2md.dla import tables as dtab                      # noqa: E402

KINDS = ("degenerate_row", "degenerate_col", "grid", "key_value", "data")


def _paths(argv):
    if argv:
        return list(argv), [os.path.basename(p) for p in argv]
    listing = os.path.join(ROOT, "05_external", "results", "Q22_paths.txt")
    with open(listing, encoding="utf-8") as handle:
        rel = [line.strip() for line in handle if line.strip()]
    return [os.path.join(ROOT, one) for one in rel], rel


def main(argv) -> int:
    paths, names = _paths(argv)
    tally = collections.Counter()
    lines = []
    for path, name in zip(paths, names):
        try:
            doc = parse.parse(path)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            tally["읽지 못한 문서"] += 1
            continue
        tally["문서"] += 1
        label = {one.path: one for one in labels.tables}
        for site in walk.tables(doc):
            table = site.table
            tally["표"] += 1
            cells_width = max((len(row.cells) for row in table.rows),
                              default=0)
            grid_width = canon.build(table)[2]
            sep = dtab.separator_column(table)
            pic = dtab._all_columns_have_picture(table)
            got = label.get(site.path)
            kind = got.kind if got is not None else "-"
            tally[kind] += 1
            if sep is not None:
                tally["구분자 열이 있다"] += 1
            if pic:
                tally["모든 열에 그림"] += 1
            if cells_width != grid_width:
                tally["두 폭이 다른 표"] += 1
                if sep is not None:
                    tally["그중 구분자 열이 있다"] += 1
                if pic:
                    tally["그중 모든 열에 그림"] += 1
            lines.append("%s %s | %s | 폭 %d/%d | 구분자 %s | 그림 %s | %s"
                         % (name, site.path, kind, cells_width, grid_width,
                            "-" if sep is None else str(sep),
                            "예" if pic else "아니오",
                            got.evidence if got is not None else "-"))
    for key in ("문서", "읽지 못한 문서", "표", "두 폭이 다른 표",
                "구분자 열이 있다", "그중 구분자 열이 있다",
                "모든 열에 그림", "그중 모든 열에 그림") + KINDS:
        print("%-18s %d" % (key, tally[key]))
    print()
    for line in sorted(lines):
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
