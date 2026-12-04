# -*- coding: utf-8 -*-
"""L-1 §1 — `sample body[5]` 의 실효 테두리를 **원문 XML 로** 보인다. 측정 전용.

    python3 05_external/tools/border_sample.py <문서> <표 안의 글자>

합성 결과(`border_worker.effective`)와 원문의 세 층을 **나란히** 낸다. 눈금선과
실제 점선 테두리를 가르려면 `val` 을 보여야 하므로 변마다 값을 적는다.
"""
from __future__ import annotations

import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import border_worker as B                                  # noqa: E402
from word2md import parse                                  # noqa: E402
from word2md.dla import walk                               # noqa: E402


def main() -> int:
    src, needle = sys.argv[1], sys.argv[2]
    styles, cond = B.style_borders(src)
    doc = parse.parse(src)
    for site in walk.tables(doc):
        table = site.table
        text = "".join(B.C.cell_text(c) for r in table.rows for c in r.cells)
        if needle not in text:
            continue
        seen, where, vals = B.effective(table, styles)
        print("%s — 보이는 선 %s · 층 %s · val %s"
              % (site.path, seen, where or "(없음)", sorted(set(vals.values()))))
        print("  ① 스타일 %r : %s" % (table.style.ident,
                                      styles.get(table.style.ident, {})))
        print("     조건 서식(`tblStylePr`)이 선을 주는가: %s"
              % cond.get(table.style.ident, False))
        print("  ② 표 선언    : %s"
              % B._edges_prop(table.props, "tblPr/tblBorders"))
        got = 0
        for ri, row in enumerate(table.rows):
            for ci, cell in enumerate(row.cells):
                edge = B._edges_prop(cell.props, "tcPr/tcBorders")
                if edge:
                    got += 1
                    print("  ③ r%dc%d     : %s" % (ri, ci, edge))
        if not got:
            print("  ③ 칸 선언    : **이 표 안에 `w:tcBorders` 가 0개다**")
    with zipfile.ZipFile(src) as zf:
        body = zf.read("word/document.xml").decode("utf-8")
    print()
    print("문서 전체의 `val=\"dotted\"`·`val=\"dashed\"` 수: %d"
          % len(re.findall(r'val="(?:dotted|dashed)"', body)))
    print("  0 이면 스크린샷의 점선은 **Word 의 표 눈금선**이다 — OOXML 에")
    print("  적히지 않고 인쇄되지 않는 화면 보조선이다")
    return 0


if __name__ == "__main__":
    sys.exit(main())
