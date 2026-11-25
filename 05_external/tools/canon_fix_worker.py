# -*- coding: utf-8 -*-
"""T1a-3 — 수정된 판별. **측정 전용.**

수정 둘 (지시 2026-11-25)
  · 좌우 전폭 열은 **떼지 않는다**
  · 앞뒤 전폭 행은 **한 번만** 떼고 반복하지 않는다. 그 뒤 퇴화 판정을
    **한 번만** 한다

읽은 대로 적는다 — 퇴화 판정은 떼어 낸 **뒤에 한 번**이다 (떼기 전에는
하지 않는다).
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import grid as _grid                          # noqa: E402
from word2md import ir0, materialize, parse                # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
import canon_worker as C                                   # noqa: E402


def judge(table, mark, origin, width):
    rows = list(range(len(table.rows)))
    sigs = [C.signature(mark[r], origin[r], width) for r in rows]
    full = {r for r in rows if sigs[r] == [width]}

    head = 0
    while head < len(rows) and rows[head] in full:
        head += 1
    tail = 0
    while tail < len(rows) - head and rows[len(rows) - 1 - tail] in full:
        tail += 1
    keep = rows[head:len(rows) - tail]

    if len(keep) <= 1 or _grid.width(table, keep) <= 1:
        why = ("행 1개 이하" if len(keep) <= 1 else "논리 열 1개")
        return "퇴화", head, tail, keep, None, None, why
    change = sum(1 for n in range(1, len(keep))
                 if sigs[keep[n]] != sigs[keep[n - 1]])
    rest = [r for r in keep if r not in full]
    cprime = (sum(1 for n in range(1, len(rest))
                  if sigs[rest[n]] != sigs[rest[n - 1]])
              if rest else None)
    kind = "레코드 후보" if change <= 1 else "서식 후보"
    return kind, head, tail, keep, change, cprime, ""


def compress(sigs, keep, full):
    """행 서명을 연속 구간으로 압축. 전폭 행은 `[전폭]` 으로 적는다."""
    name, order = {}, []
    out = []
    run_key, run_n = None, 0

    def label(sig):
        key = tuple(sig)
        if key not in name:
            name[key] = chr(ord("A") + len(order)) if len(order) < 26 \
                else "Z%d" % (len(order) - 25)
            order.append(key)
        return name[key]

    for r in keep:
        here = "[전폭]" if r in full else label(sigs[r])
        if here == run_key:
            run_n += 1
        else:
            if run_key is not None:
                out.append(run_key if run_n == 1
                           else "%s×%d" % (run_key, run_n))
            run_key, run_n = here, 1
    if run_key is not None:
        out.append(run_key if run_n == 1 else "%s×%d" % (run_key, run_n))
    book = ["%s=%s" % (name[k], list(k)) for k in order]
    return " ".join(out), book


def row_kind(table, index):
    """떼어 낸 **행** 조각의 내용 종류. 그 행의 칸만 본다."""
    texts = pics = blocks = 0
    for cell in table.rows[index].cells:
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
                "rows": len(table.rows), "bad": bad[:3],
                "grid": ["".join(line) for line in mark]}
        if bad:
            got["tables"].append(item)
            continue
        kind, head, tail, keep, change, cprime, why = judge(
            table, mark, origin, width)
        sigs = [C.signature(mark[r], origin[r], width)
                for r in range(len(table.rows))]
        full = {r for r in range(len(table.rows)) if sigs[r] == [width]}
        flow, book = compress(sigs, keep, full)
        item.update({"kind": kind, "head": head, "tail": tail, "why": why,
                     "change": change, "cprime": cprime, "sigs": sigs,
                     "flow": flow, "book": book,
                     "cut": sorted(set(range(head))
                                   | set(range(len(table.rows) - tail,
                                               len(table.rows)))),
                     "edge_kind": [row_kind(table, r) for r in range(head)]
                     + [row_kind(table, r)
                        for r in range(len(table.rows) - tail,
                                       len(table.rows))],
                     "mid_full": len([r for r in keep if r in full])})
        # A-4 가 문단으로 꺼내는 행 (`data` 표에만 계획이 있다)
        roles = tuple(label.roles or ())
        plan = {}
        if label.kind == "data" and len(roles) == len(table.rows):
            plan = materialize._plan(table, roles)
        a4 = set()
        for key in ("r1_cut", "r1_drop"):
            a4 |= {int(x) for x in plan.get(key, "").split(",") if x}
        item["a4"] = sorted(a4)
        item["a4_scope"] = label.kind == "data"
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
