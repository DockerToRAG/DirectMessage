# -*- coding: utf-8 -*-
"""`D-28` 이 적은 **41건**을 재현한다 — `abstract_regrade.py` 의 43건과의 차이.

`abstract_regrade.py` 는 `91db7a2^`(= D-27 **뒤**)의 분기 순서를 재현한다.
그런데 D-28 의 41건은 `TOOLS.md` 가 적은 측정 커밋 **`f834e27`**(= D-27
**앞**)에서 잰 값이다. 그 시점에는 `filled == 1 → degenerate_row` 분기가
`abstract` **앞**에 있어서 표 몇 개를 먼저 집어갔다.

이 도구는 그 분기를 되살려 **차이가 D-27 때문인지**만 확인한다. 기준
(`ABSTRACT_CRITERION.md`)을 바꾸지 않는다 — 수치를 하나도 다시 가르지
않고 모집단의 크기만 센다.

`filled_rows` 는 `f834e27` 에서 그대로 옮겼다.

    python3 05_external/tools/abstract_reconcile.py <경로...>
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
# `-I` 는 스크립트 디렉터리를 경로에서 뺀다. 형제 도구를 부르므로 더한다
sys.path.insert(0, HERE)

from word2md import ir0, parse                           # noqa: E402
from word2md.dla import tables as dtab, walk             # noqa: E402

from abstract_regrade import (_holds_a_section,          # noqa: E402
                              _one_cell_outweighs_rest, cell_text,
                              dataset_of, grade_d)


def filled_rows(table: ir0.Table) -> int:
    """`f834e27` 에서 그대로 옮겼다. 내용이 있는 행의 수 (글자 또는 그림)."""
    return sum(1 for row in table.rows
               if any(dtab._text(cell.blocks).strip()
                      or dtab._has_picture(cell.blocks)
                      for cell in row.cells))


def reaches_abstract_f834e27(table: ir0.Table) -> bool:
    rows, cols = dtab.dimensions(table)
    if rows == 1:
        return False
    if filled_rows(table) == 1:
        return False                      # ← D-27 이 지운 분기
    if cols == 1 and rows >= 2:
        return False
    if dtab._all_columns_have_picture(table):
        return False
    return _one_cell_outweighs_rest(table) and _holds_a_section(table)


def reaches_abstract_91db7a2(table: ir0.Table) -> bool:
    rows, cols = dtab.dimensions(table)
    if rows == 1:
        return False
    if cols == 1 and rows >= 2:
        return False
    if dtab._all_columns_have_picture(table):
        return False
    return _one_cell_outweighs_rest(table) and _holds_a_section(table)


def main(argv) -> int:
    old = new = 0
    docs_old, docs_new = set(), set()
    gained = []
    grade_old = {}
    for path in sorted(argv):
        try:
            doc = parse.parse(path)
            sites = walk.tables(doc)
        except Exception:
            continue
        for site in sites:
            table = site.table
            a = reaches_abstract_f834e27(table)
            b = reaches_abstract_91db7a2(table)
            if a:
                old += 1
                docs_old.add(path)
                grade_old[grade_d(table)] = grade_old.get(grade_d(table), 0) + 1
            if b:
                new += 1
                docs_new.add(path)
            if b and not a:
                texts = [cell_text(c) for row in table.rows
                         for c in row.cells]
                gained.append((dataset_of(path), os.path.basename(path)[:46],
                               site.path, dtab.dimensions(table),
                               filled_rows(table), grade_d(table),
                               [t[:50] for t in texts if t][:4]))
    print("| 분기 순서 | 모집단 P | 문서 |")
    print("|---|---:|---:|")
    print("| `f834e27` (D-27 앞 — D-28 이 잰 시점) | **%d** | %d |"
          % (old, len(docs_old)))
    print("| `91db7a2^` (D-27 뒤) | **%d** | %d |" % (new, len(docs_new)))
    print()
    print("`f834e27` 에서의 기준 D 분포: %s"
          % " · ".join("%s %d" % kv for kv in sorted(grade_old.items())))
    print()
    print("## D-27 이 `abstract` 로 흘려보낸 표 (%d건)" % len(gained))
    print()
    for item in gained:
        print("    %s %s %s  %dx%d filled=%d  D=%s"
              % (item[0], item[1], item[2], item[3][0], item[3][1],
                 item[4], item[5]))
        for text in item[6]:
            print("        %s" % text)
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
