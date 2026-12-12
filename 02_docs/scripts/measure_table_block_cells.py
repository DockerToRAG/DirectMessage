# -*- coding: utf-8 -*-
"""표 측정 — 블록 셀과 관계 구조 신호. **측정만 한다.**

결과 해석은 `02_docs/12_table_block_cells.md` 에 있다. 제품 코드가 아니므로
`03_src` 에 두지 않고, 게이트가 아니므로 `04_check` 에도 두지 않는다.

    PYTHONPATH=03_src python3 -I 02_docs/scripts/measure_table_block_cells.py
"""

from __future__ import annotations

import collections
import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                               # noqa: E402
from word2md.dla import pipeline, stats, walk                # noqa: E402
from word2md.dla import tables as dtab                       # noqa: E402

SIGNALS = ("(a) tblHeader", "(b) 첫행만 굵게·음영", "(c) 폭 균일")


def shaded(cell: ir0.Cell) -> bool:
    """`tcPr/shd` 가 실제로 칠했는가. `auto`·`clear` 는 칠하지 않은 것이다."""
    prop = cell.props.get("tcPr/shd")
    if prop is None:
        return False
    return not (prop.get("fill", "auto") in ("auto", "")
                and prop.val in ("clear", "nil", ""))


def bold_cell(cell: ir0.Cell) -> bool:
    paras = [b for b in cell.blocks
             if isinstance(b, ir0.Paragraph) and b.text.strip()]
    return bool(paras) and all(stats.para_bold(p) for p in paras)


def header_row(row: ir0.Row) -> bool:
    prop = row.props.get("trPr/tblHeader")
    return prop is not None and prop.val not in ("0", "false")


def header_ish(row: ir0.Row) -> bool:
    return bool(row.cells) and all(bold_cell(c) or shaded(c) for c in row.cells)


def block_kinds(children) -> set:
    """셀 하나가 담은 블록 종류. `artifact/empty` 는 세지 않는다."""
    found = set()
    filled = [n for n in children if n.tag not in ("table", "artifact")
              and (n.text or "").strip()]
    if len(filled) >= 2:
        found.add("문단2+")
    if any(n.tag == "list_item" for n in children):
        found.add("목록")
    if any(n.tag == "heading" for n in children):
        found.add("제목")
    if any(n.tag == "table" for n in children):
        found.add("중첩표")
    if any(n.tag in ("figure", "chart") for n in children):
        found.add("그림·차트")
    return found


def main() -> int:
    docs = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))

    per_signal = collections.Counter()
    cross_abc, cross_ab = collections.Counter(), collections.Counter()
    m1, m3 = [], []

    for path in docs:
        case = unicodedata.normalize("NFC", os.path.basename(path))[:-len(".docx")]
        doc = parse.parse(path)
        out = pipeline.run(doc)
        children = collections.defaultdict(list)
        for node in out.refined:
            children[node.parent].append(node)
        label = {t.path: t for t in out.tables}

        for site in walk.tables(doc):
            item = label[site.path]
            if not (item.rows >= 2 and item.cols >= 2):
                continue

            kinds, blocks = collections.Counter(), 0
            for r, row in enumerate(site.table.rows):
                for c in range(len(row.cells)):
                    found = block_kinds(
                        children.get("%s.r%dc%d" % (site.path, r, c), []))
                    if found:
                        blocks += 1
                        kinds.update(found)
            gfm = blocks == 0

            rows = site.table.rows
            first = rows[0] if rows else None
            a = bool(first is not None and header_row(first))
            b = bool(first is not None and header_ish(first)
                     and not any(header_ish(x) for x in rows[1:]))
            widths = {sum(x.grid_span for x in x_.cells)
                      for x_ in rows if x_.cells}
            c_sig = len(widths) == 1

            for name, value in zip(SIGNALS, (a, b, c_sig)):
                per_signal[name] += value
            form = "GFM가능" if gfm else "GFM불가"
            cross_abc[(item.kind, form,
                       "신호있음" if (a or b or c_sig) else "신호없음")] += 1
            cross_ab[(item.kind, form,
                      "신호있음" if (a or b) else "신호없음")] += 1

            if not gfm:
                m1.append((case, site.path, item.kind,
                           "%dx%d" % (item.rows, item.cols), blocks,
                           "·".join(sorted(kinds)), a, b, c_sig))
            if item.kind in ("grid", "abstract"):
                cells = [x for row in rows for x in row.cells]
                lens = sorted((len(dtab._text(x.blocks).strip()) for x in cells),
                              reverse=True)
                ratio = lens[0] / max(1, sum(lens[1:])) if len(lens) > 1 else 0.0
                m3.append((case, site.path, item.kind,
                           dtab._all_columns_have_picture(site.table),
                           round(ratio, 3), dtab._holds_a_section(site.table)))

    total = sum(cross_abc.values())
    print("== 신호별 발생 빈도 (대상 %d표) ==" % total)
    for name in SIGNALS:
        print("   %-24s 참 %2d / %d" % (name, per_signal[name], total))

    for title, table in (("(a) ∨ (b) ∨ (c)", cross_abc), ("(a) ∨ (b)", cross_ab)):
        print()
        print("== 교차표 %s ==" % title)
        print("   %-9s %-9s %-9s %s" % ("라벨", "GFM", "관계신호", "표 수"))
        for key in sorted(table):
            print("   %-9s %-9s %-9s %d" % (key + (table[key],)))

    print()
    print("== M1: 블록 셀이 하나 이상인 표 ==")
    for row in m1:
        print("   %-20s %-12s %-9s %-6s 블록셀%-3d %-12s "
              "(a)=%-5s (b)=%-5s (c)=%s" % row)
    if not m1:
        print("   0 건")

    print()
    print("== M3: D1 추론 분기의 특징값 ==")
    print("   ① 모든 열에 그림·차트  ② 최대 셀 / 나머지 합  ③ 문단 2+")
    for row in m3:
        print("   %-20s %-12s %-9s ①=%-6s ②=%-8s ③=%s" % row)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
