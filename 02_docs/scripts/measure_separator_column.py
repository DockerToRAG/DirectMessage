# -*- coding: utf-8 -*-
"""**구분자 열**이 있는 표를 센다. 측정만 한다.

③의 판정(사용자 결정 2026-11-17)을 조건별로 갈라 세고, **기각한 두 안**이
어디서 깨지는지도 같이 센다.

    PYTHONPATH=03_src python3 02_docs/scripts/measure_separator_column.py

조건
----

    구분자 셀    비어 있지 않고, 유니코드 일반 범주 L*·N* 글자가 하나도 없다
    (1) 완화     그 열의 **비어 있지 않은 칸이 모두** 구분자 셀
    (1) 짝       모든 행에서  구분자 칸이 찼다  ⟺  왼쪽 키 칸이 찼다
    (2) 내부     0 < 열 < 폭-1 이고 **양옆이 비구분자 열**
    (3) 관계     (a) tblHeader 선언 · (b) 첫 행 서식 대비가 **모두 거짓**

**기호를 나열하지 않는다** — 범주로만 가른다.
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                      # noqa: E402
from word2md.dla import stats as _stats             # noqa: E402
from word2md.dla import walk                        # noqa: E402


def _text(blocks) -> str:
    out = []
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    out.append(_text(cell.blocks))
        elif isinstance(block, ir0.Sdt):
            out.append(_text(block.blocks))
    return "".join(out)


def _wordy(text: str) -> bool:
    """글자(L*) 또는 수(N*)가 하나라도 있는가."""
    return any(unicodedata.category(ch)[0] in ("L", "N") for ch in text)


def _separator(text: str) -> bool:
    body = text.strip()
    return bool(body) and not _wordy(body)


def _grid(table: ir0.Table):
    """행별 셀 글자. 병합을 펼치지 않는다 — `tables.py` 와 같은 격자."""
    return [[_text(cell.blocks).strip() for cell in row.cells]
            for row in table.rows]


def _at(grid, r: int, c: int) -> str:
    row = grid[r]
    return row[c] if c < len(row) else ""


def _column_kind(grid, c: int):
    """(비어있지 않은 칸 수, 구분자 칸 수)."""
    filled = seps = 0
    for r in range(len(grid)):
        body = _at(grid, r, c)
        if body:
            filled += 1
            if _separator(body):
                seps += 1
    return filled, seps


def _lax(grid, c: int) -> bool:
    filled, seps = _column_kind(grid, c)
    return filled > 0 and filled == seps


def _strict(grid, c: int) -> bool:
    return all(_separator(_at(grid, r, c)) for r in range(len(grid)))


def _paired(grid, c: int) -> bool:
    """짝 조건 — 구분자 칸과 왼쪽 키 칸이 **같이** 차고 같이 빈다."""
    if c == 0:
        return False
    for r in range(len(grid)):
        if bool(_at(grid, r, c)) != bool(_at(grid, r, c - 1)):
            return False
    return True


def _inner(grid, c: int) -> bool:
    width = max((len(row) for row in grid), default=0)
    if not 0 < c < width - 1:
        return False
    return not _lax(grid, c - 1) and not _lax(grid, c + 1)


def _relation(table: ir0.Table) -> bool:
    """관계 신호. 참이면 **머리행이 있는 표**이므로 풀지 않는다.

    `dla/stats.header_row` 를 그대로 쓴다 — (a) `tblHeader` 선언, (b) 첫 행
    서식 대비. 측정이 제품과 다른 판정을 쓰면 측정이 뜻을 잃는다.
    """
    return _stats.header_row(table)


def main() -> int:
    docs = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))

    tally = dict.fromkeys(
        ("표", "엄격", "완화", "완화∧짝", "내부", "관계거짓",
         "엄격∧(2)∧(3)", "완화∧(2)∧(3)", "완화∧짝∧(2)∧(3)"), 0)
    hits = []
    rejects = []

    for src in docs:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(src))[:-len(".docx")]
        doc = parse.parse(src)
        for site in walk.tables(doc):
            table = site.table
            grid = _grid(table)
            width = max((len(row) for row in grid), default=0)
            tally["표"] += 1
            calm = not _relation(table)
            if calm:
                tally["관계거짓"] += 1
            for c in range(width):
                strict, lax = _strict(grid, c), _lax(grid, c)
                pair, inner = _paired(grid, c), _inner(grid, c)
                tally["엄격"] += strict
                tally["완화"] += lax
                tally["완화∧짝"] += lax and pair
                tally["내부"] += inner
                if strict and inner and calm:
                    tally["엄격∧(2)∧(3)"] += 1
                if lax and inner and calm:
                    tally["완화∧(2)∧(3)"] += 1
                    if not pair:
                        rejects.append("%s %s c%d %r"
                                       % (case, site.path, c,
                                          [_at(grid, r, c)
                                           for r in range(len(grid))]))
                if lax and pair and inner and calm:
                    tally["완화∧짝∧(2)∧(3)"] += 1
                    hits.append("%s %s c%d %d×%d"
                                % (case, site.path, c, len(grid), width))

    for key in ("표", "엄격", "완화", "완화∧짝", "내부", "관계거짓",
                "엄격∧(2)∧(3)", "완화∧(2)∧(3)", "완화∧짝∧(2)∧(3)"):
        print("%-22s %d" % (key, tally[key]))
    print()
    print("── 채택안이 고르는 표 ──")
    for line in hits or ["   없음"]:
        print("   %s" % line)
    print()
    print("── 짝 조건이 **빼낸** 열 (단순 완화의 오탐) ──")
    for line in rejects or ["   없음"]:
        print("   %s" % line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
