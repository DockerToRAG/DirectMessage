# -*- coding: utf-8 -*-
"""Q-45 — `_roles` 를 `canon.is_full` 로 모은 뒤 **라벨이 바뀐 행**을 센다.

    python3 05_external/tools/q45_roles.py [경로...]

경로를 주지 않으면 `05_external/results/Q22_paths.txt` 를 읽는다.

`abstract_regrade.py` 와 같은 규약이다 — 지금 트리에 없는 전 정의를 **그대로
옮겨 적는다.** 옮긴 것이 원본과 같은지는 아래로 확인한다.

    git show 5c907d9:03_src/word2md/dla/tables.py   # `roles` 함수

전 정의는 전폭을 **선언이 `0` 에서 격자 폭까지**로 가른다. `gridBefore`·
`gridAfter` 로 양 끝이 행 밖인 행과, 셀이 격자 끝까지 닿지 않는 행은 전폭에서
떨어진다. 새 정의(`canon.is_full`)는 **그 행의 행 밖이 아닌 칸 전부**를 본다.
"""

from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import grid, parse                             # noqa: E402
from word2md.dla import pipeline, walk                       # noqa: E402
from word2md.dla import tables as dtab                       # noqa: E402


def old_roles(table):
    """`5c907d9` 의 `roles` 를 그대로 옮겼다. **고치지 않는다.**"""
    every = grid.spans(table)
    width = max((row[-1][1] for row in every if row), default=0)
    out = []
    for row, cells in zip(table.rows, every):
        void = all(dtab._empty_cell(cell) for cell in row.cells)
        full = (len(cells) == 1 and cells[0][0] == 0
                and cells[0][1] == width and width > 0)
        if full:
            out.append("void" if void else "full")
        else:
            out.append("blank" if void else "body")
    return tuple(out)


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
    docs, tabs = set(), set()
    moves = collections.Counter()
    lines = []
    for path in paths:
        try:
            doc = parse.parse(path)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            continue
        kind = {one.path: one.kind for one in labels.tables}
        for site in walk.tables(doc):
            table = site.table
            was, now = old_roles(table), dtab.roles(table)
            tally["행"] += len(was)
            tally["표"] += 1
            for index, (before, after) in enumerate(zip(was, now)):
                if before == after:
                    continue
                tally["바뀐 행"] += 1
                moves["%s → %s" % (before, after)] += 1
                docs.add(os.path.basename(path))
                tabs.add((os.path.basename(path), site.path))
                lines.append("%s %s r%d %s → %s (%s)"
                             % (os.path.basename(path)[:26], site.path,
                                index, before, after,
                                kind.get(site.path, "-")))
    print("표 %d · 행 %d · **바뀐 행 %d** · 표 %d개 · 문서 %d개"
          % (tally["표"], tally["행"], tally["바뀐 행"], len(tabs),
             len(docs)))
    for key in sorted(moves):
        print("   %-16s %d행" % (key, moves[key]))
    print()
    for line in sorted(lines):
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
