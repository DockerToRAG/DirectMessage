# -*- coding: utf-8 -*-
"""Q-45 2회차 — **열 좌표를 셀 색인으로 쓰는 자리**의 분모를 센다.

    python3 05_external/tools/q45_cols.py [경로...]

경로를 주지 않으면 `05_external/results/Q22_paths.txt` 를 읽는다.

## 무엇이 의심스러운가

`dla/tables.py` 의 `separator_column` 과 `_all_columns_have_picture` 는
`width = max(len(row.cells))` 로 폭을 잡고 그 `width` 로 `range` 를 돌며
`row.cells[index]` 를 집는다. **`index` 는 열 좌표인데 셀 색인으로 쓰인다** —
`gridSpan`·`gridBefore`·`hMerge` 가 있으면 둘이 다르다. 전폭 행 정의의 결함과
자리는 다르고 뿌리(격자 좌표와 선언 좌표를 섞는 것)는 같다.

이 도구는 **고치지 않는다.** 두 좌표가 실제로 갈리는 표가 몇이고, 그 가운데
두 함수의 답이 라벨을 가르는 자리에 몇 개가 걸리는지 센다.

    셀 색인 폭      max(len(row.cells))      선언만 센다
    격자 폭         canon.build 의 width     gridSpan·gridBefore·gridAfter 를 넣는다
"""

from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon, parse                            # noqa: E402
from word2md.dla import pipeline, walk                       # noqa: E402
from word2md.dla import tables as dtab                       # noqa: E402


def main(argv) -> int:
    if argv:
        paths = list(argv)
    else:
        listing = os.path.join(ROOT, "05_external", "results",
                               "Q22_paths.txt")
        paths = [os.path.join(ROOT, line.strip())
                 for line in open(listing, encoding="utf-8")
                 if line.strip()]
    tally = collections.Counter()
    lines = []
    for path in paths:
        try:
            doc = parse.parse(path)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            tally["읽지 못한 문서"] += 1
            continue
        kind = {one.path: one.kind for one in labels.tables}
        for site in walk.tables(doc):
            table = site.table
            tally["표"] += 1
            cells_width = dtab.dimensions(table)[1]
            grid_width = canon.build(table)[2]
            sep = dtab.separator_column(table)
            pic = dtab._all_columns_have_picture(table)
            if sep is not None:
                tally["구분자 열이 있다"] += 1
            if pic:
                tally["모든 열에 그림"] += 1
            if cells_width == grid_width:
                continue
            tally["두 폭이 다른 표"] += 1
            if sep is not None:
                tally["그중 구분자 열이 있다"] += 1
            if pic:
                tally["그중 모든 열에 그림"] += 1
            lines.append("%-26s %-12s 셀 색인 폭 %2d · 격자 폭 %2d · %s%s%s"
                         % (os.path.basename(path)[:26], site.path,
                            cells_width, grid_width,
                            kind.get(site.path, "-"),
                            " · 구분자 열 %d" % sep if sep is not None else "",
                            " · 모든 열에 그림" if pic else ""))
    for key in ("표", "두 폭이 다른 표", "구분자 열이 있다",
                "그중 구분자 열이 있다", "모든 열에 그림",
                "그중 모든 열에 그림", "읽지 못한 문서"):
        print("%-18s %d" % (key, tally[key]))
    print()
    for line in sorted(lines):
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
