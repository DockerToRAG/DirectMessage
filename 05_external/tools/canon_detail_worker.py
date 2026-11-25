# -*- coding: utf-8 -*-
"""T1a-2 의 일꾼. 격자와 서명은 `canon_worker` 의 것을 **그대로** 쓴다."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import grid as _grid                          # noqa: E402
from word2md import ir0, parse                             # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
import canon_worker as C                                   # noqa: E402

OUT = C.OUT


def judge(table, mark, origin, width):
    """`canon_worker.judge` 와 같은 절차 + **퇴화가 걸린 자리**를 적는다."""
    rows = list(range(len(table.rows)))
    cols = list(range(width))
    head = tail = left = right = 0
    first = True
    while True:
        if len(rows) <= 1:
            return ("퇴화", head, tail, left, right, None, cols,
                    "행 1개 이하" if first else "가장자리를 떼고 나니 행 1개 이하")
        if _grid.width(table, rows) <= 1:
            return ("퇴화", head, tail, left, right, None, cols, "논리 열 1개")
        if len(cols) <= 1:
            return ("퇴화", head, tail, left, right, None, cols,
                    "가장자리를 떼고 나니 격자 열 1개")
        first = False
        sigs = [C.signature([mark[r][c] for c in cols],
                            [origin[r][c] for c in cols], len(cols))
                for r in rows]
        full = [n for n, s in enumerate(sigs) if s == [len(cols)]]
        cut_head = 0
        while cut_head < len(rows) and cut_head in full:
            cut_head += 1
        cut_tail = 0
        while cut_tail < len(rows) - cut_head \
                and (len(rows) - 1 - cut_tail) in full:
            cut_tail += 1
        if cut_head or cut_tail:
            head += cut_head
            tail += cut_tail
            rows = rows[cut_head:len(rows) - cut_tail]
            continue
        got_left, got_right = C.edges(mark, origin, len(cols), rows)
        if cols and (got_left or got_right) and \
                got_left + got_right < len(cols):
            left += got_left
            right += got_right
            cols = cols[got_left:len(cols) - got_right]
            continue
        change = sum(1 for n in range(1, len(sigs)) if sigs[n] != sigs[n - 1])
        kind = "레코드 후보" if change <= 1 else "서식 후보"
        return kind, head, tail, left, right, change, cols, ""


def why_one(table):
    """논리 열이 1개가 된 이유 — 빈 열 / 그림만 있는 열 / 기타."""
    body = [c for row in table.rows for c in row.cells]
    text = any(C.cell_text(c).strip() for c in body)
    pic = any(C.pictured(c) for c in body)
    if not text and not pic:
        return "빈 열 (글자·그림 0)"
    if not text and pic:
        return "그림만 있는 열"
    if text and not pic:
        return "기타 — 글자는 있다. 모든 행이 격자 전폭을 한 칸으로 덮는다"
    return "기타 — 글자와 그림이 함께 있다"


def piece_kind(table, rows, cols):
    """떼어 낸 조각의 내용 종류."""
    texts, pics, blocks = 0, 0, 0
    for r in rows:
        for cell in table.rows[r].cells:
            got = C.cell_text(cell).strip()
            if got:
                texts += 1
            if C.pictured(cell):
                pics += 1
            paras = [b for b in cell.blocks
                     if isinstance(b, ir0.Paragraph) and b.text.strip()]
            if len(paras) >= 2 or any(p.numbering is not None for p in paras):
                blocks += 1
    if blocks:
        return "여러 문단·목록"
    if pics and not texts:
        return "그림"
    if pics:
        return "글자 + 그림"
    if texts:
        return "글자"
    return "빈 칸"


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src)}
    golden = os.path.exists(os.path.join(
        ROOT, "00_test",
        os.path.basename(src)[:-len(".docx")] + ".golden.md"))
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        mark, origin, width, note, bad = C.build(table)
        item = {"path": label.path, "d1": label.kind, "width": width,
                "rows": len(table.rows), "bad": bad[:3], "golden": golden,
                "grid": ["".join(line) for line in mark],
                "dots": sum(line.count(OUT) for line in mark)}
        if bad:
            got["tables"].append(item)
            continue
        kind, head, tail, left, right, change, cols, why = judge(
            table, mark, origin, width)
        sigs = [C.signature(mark[r], origin[r], width)
                for r in range(len(table.rows))]
        item.update({"kind": kind, "head": head, "tail": tail, "left": left,
                     "right": right, "change": change, "why": why,
                     "sigs": sigs, "logical": _grid.width(table),
                     "one_why": why_one(table) if why == "논리 열 1개" else ""})
        # 논리 열 단위의 가장자리 열 수
        keep = list(range(len(table.rows)))[head:len(table.rows) - tail] \
            or list(range(len(table.rows)))
        marks = _grid.columns(table, keep)
        def logical_span(lo, hi):
            return max(0, sum(1 for m in marks if lo <= m < hi) - (1 if lo in marks else 0)) \
                if hi > lo else 0
        item["left_logical"] = logical_span(0, left) if left else 0
        item["right_logical"] = logical_span(width - right, width) \
            if right else 0
        # 중간 전폭 행
        inner = list(range(len(table.rows)))[head:len(table.rows) - tail]
        mid = [r for r in inner if sigs[r] == [width]]
        item["mid_full"] = len(mid)
        rest = [r for r in inner if sigs[r] != [width]]
        item["cprime"] = (sum(1 for n in range(1, len(rest))
                              if sigs[rest[n]] != sigs[rest[n - 1]])
                          if rest else None)
        # 떼어 낸 조각
        pieces = []
        for r in range(head):
            pieces.append({"side": "앞 행", "kind": piece_kind(table, [r],
                                                              None)})
        for r in range(len(table.rows) - tail, len(table.rows)):
            pieces.append({"side": "뒤 행", "kind": piece_kind(table, [r],
                                                              None)})
        if left:
            pieces.append({"side": "좌 열", "kind": piece_kind(
                table, [inner[0]] if inner else [0], None)})
        if right:
            pieces.append({"side": "우 열", "kind": piece_kind(
                table, [inner[0]] if inner else [0], None)})
        item["pieces"] = pieces
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
