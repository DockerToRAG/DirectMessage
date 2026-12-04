# -*- coding: utf-8 -*-
"""`abstract` 로 분류됐던 표를 **다시 가른다** (`ABSTRACT_CRITERION.md`).

`decide.py` 와 같은 규약이다 — **제품 코드를 고치지 않고** 바깥에서 다시
평가한다. 살아 있는 함수는 `dla/tables.py` 에서 불러 쓰고, `D-28` 이 지운
두 함수(`_one_cell_outweighs_rest` · `_holds_a_section`)와 `_paragraphs` 는
`91db7a2^` 에서 **그대로 옮겨 적는다**.

옮겨 적는 이유: 그 함수가 지금 트리에 없으므로 부를 수 없다. 옮긴 것이
원본과 같은지는 아래 주석의 git 참조로 확인한다.

    git show 91db7a2^:03_src/word2md/dla/tables.py

기준은 `05_external/ABSTRACT_CRITERION.md` 에 **측정 전에** 적었다.

    python3 05_external/tools/abstract_regrade.py <경로...>
"""

from __future__ import annotations

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, parse                           # noqa: E402
from word2md.dla import tables as dtab, walk             # noqa: E402
import fullrow                                           # noqa: E402


# ── `91db7a2^` 에서 그대로 옮긴 세 함수 ──────────────────────────────

def _paragraphs(cell: ir0.Cell) -> int:
    """셀에 **직접** 담긴 글자 있는 문단의 수."""
    return sum(1 for block in cell.blocks
               if isinstance(block, ir0.Paragraph) and block.text.strip())


def _one_cell_outweighs_rest(table: ir0.Table) -> bool:
    cells = [cell for row in table.rows for cell in row.cells]
    lengths = sorted((len(dtab._text(cell.blocks).strip()) for cell in cells),
                     reverse=True)
    if len(lengths) < 2:
        return False
    return lengths[0] > sum(lengths[1:])


def _holds_a_section(table: ir0.Table) -> bool:
    return any(_paragraphs(cell) >= 2
               for row in table.rows for cell in row.cells)


# ── 모집단 P — 삭제된 분기 순서를 그대로 재현한다 ────────────────────

def reaches_abstract(table: ir0.Table) -> bool:
    rows, cols = dtab.dimensions(table)
    if rows == 1:
        return False                      # degenerate_row 가 먼저 집어간다
    if cols == 1 and rows >= 2:
        return False                      # degenerate_col
    if dtab._all_columns_have_picture(table):
        return False                      # grid
    return _one_cell_outweighs_rest(table) and _holds_a_section(table)


# ── 기준 S · H · D ──────────────────────────────────────────────────

def full_width_rows(table: ir0.Table):
    """(전폭 병합 행의 번호, 표의 폭). 기준 S.

    전폭 행의 정의는 `fullrow` **한 곳**에 있다. `덮은 칸 ≥ 2` 는 이 기준이
    따로 요구하는 것이다 — **병합이 실제로 있는** 행만 S 로 센다.
    """
    width = fullrow.width_of(table)
    found = [index for index, _cell, span in fullrow.full_cells(table)
             if span >= 2]
    return found, width


def cell_text(cell: ir0.Cell) -> str:
    return dtab._text(cell.blocks).strip()


def grade_d(table: ir0.Table) -> str:
    """D-28 이 쓴 기준. 눈으로 가른 것을 기계로 다시 가른다."""
    texts = [cell_text(c) for row in table.rows for c in row.cells]
    texts = [t for t in texts if t]
    first = [cell_text(row.cells[0]) for row in table.rows if row.cells]
    first = [t for t in first if t]
    if len(texts) == 1:
        return "한절포장"
    if len([t for t in first if len(t) <= 30]) >= 2:
        return "키-값"
    return "모호"


def dataset_of(path: str) -> str:
    if "/pandoc/" in path:
        return "A"
    if "/bizdocbench/" in path:
        return "B"
    if "/docx-corpus/" in path:
        return "C"
    return "우리"


# ── 측정 ────────────────────────────────────────────────────────────

def describe(table: ir0.Table, wide, width) -> list:
    """표 한 개를 사람이 읽을 줄로. 긴 글자는 길이와 문단 수를 함께 적는다."""
    out = []
    for index, row in enumerate(table.rows):
        marks = []
        for cell in row.cells:
            got = cell_text(cell)
            para = _paragraphs(cell)
            if len(got) > 70:
                got = "%s… (총 %d자 · 문단 %d개)" % (got[:70], len(got), para)
            elif not got:
                got = "(빔)"
            marks.append(got)
        tag = "전폭" if index in wide else "    "
        out.append("        r%-2d %s span=%-3d %s"
                   % (index, tag, sum(c.grid_span for c in row.cells),
                      " | ".join(marks)))
    return out


def main(argv) -> int:
    files = {}
    for path in argv:
        files.setdefault(dataset_of(path), []).append(path)

    cross = {}
    holds = {}
    rows_out = []
    seen = {}
    for name in sorted(files):
        paths = sorted(files[name])
        ok = bad = 0
        for path in paths:
            try:
                doc = parse.parse(path)
                sites = walk.tables(doc)
            except Exception:
                bad += 1
                continue
            ok += 1
            for site in sites:
                table = site.table
                if not reaches_abstract(table):
                    continue
                wide, width = full_width_rows(table)
                s = "S성립" if wide else "S불성립"
                d = grade_d(table)
                h = any(_paragraphs(table.rows[i].cells[0]) >= 2
                        for i in wide)
                cross[(name, d, s)] = cross.get((name, d, s), 0) + 1
                if h:
                    holds[name] = holds.get(name, 0) + 1
                rows_out.append((name, os.path.basename(path), site.path,
                                 dtab.dimensions(table), width, wide, d, s, h,
                                 table))
        seen[name] = (len(paths), ok, bad)

    print("## 분모")
    print()
    print("| 집합 | 파일 | 잰 것 | 재지 못한 것 |")
    print("|---|---:|---:|---:|")
    for name in sorted(seen):
        print("| %s | %d | %d | %d |" % ((name,) + seen[name]))
    print()
    print("모집단 P (삭제된 `abstract` 분기에 닿는 표): **%d건 · %d문서**"
          % (len(rows_out), len(set((r[0], r[1]) for r in rows_out))))
    print()

    print("## 기준 D × 기준 S 교차표")
    print()
    print("| 집합 | 기준 D | S성립 (전폭 행 있다) | S불성립 | 합 |")
    print("|---|---|---:|---:|---:|")
    for name in sorted(seen):
        for d in ("한절포장", "키-값", "모호"):
            a = cross.get((name, d, "S성립"), 0)
            b = cross.get((name, d, "S불성립"), 0)
            if a or b:
                print("| %s | %s | %d | %d | %d |" % (name, d, a, b, a + b))
    a = sum(v for k, v in cross.items() if k[2] == "S성립")
    b = sum(v for k, v in cross.items() if k[2] == "S불성립")
    print("| **합** | | **%d** | **%d** | **%d** |" % (a, b, a + b))
    print()
    print("기준 H (전폭 행이 문단 2개 이상을 담았다): %s"
          % " · ".join("%s %d건" % (k, v) for k, v in sorted(holds.items()))
          or "0건")
    print()

    print("## 예시 — 원문 그대로")
    print()
    for want, limit in (("S성립", 8), ("S불성립", 4)):
        picked = [r for r in rows_out if r[7] == want]
        print("### %s (%d건 중 %d건)" % (want, len(picked),
                                        min(limit, len(picked))))
        print()
        for r in picked[:limit]:
            print("    %s %s %s  %dx%d 폭=%d 전폭행=%s  D=%s H=%s"
                  % (r[0], r[1][:46], r[2], r[3][0], r[3][1], r[4],
                     r[5] or "없음", r[6], "예" if r[8] else "아니오"))
            for line in describe(r[9], r[5], r[4]):
                print(line)
            print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
