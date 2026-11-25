# -*- coding: utf-8 -*-
"""T1a-5 — 정규형 분류 확정. **측정 전용.**

## 토글 넷

기준선은 **T1a-3** 이다 — 전폭 = 격자 서명이 `[격자 폭]` · 가장자리 =
앞뒤의 연속 전폭 행(한 번) · 퇴화 = 뗀 뒤 행 ≤ 1 **또는** 논리 열 ≤ 1 ·
분류 = `c`(남은 행 전부의 변화점).

    a  가장자리 정의   본문 행(전폭도 빈 행도 아닌 행)의 앞뒤만 뗀다.
                      변화점도 **본문 행 사이**로 센다 (c′) — "본문 행" 이
                      여기서 들어오므로 c→c′ 가 이 토글에 딸린다
    b  전폭 정의      `·` 가 아닌 칸 전부를 원점 하나가 덮으면 전폭.
                      서명은 논리 열 단위, 모든 행에서 `·` 인 열은 뺀다
    c  되풀이         같은 서명이 떨어진 두 구간 이상에 있으면 레코드 후보
    d  퇴화 정의      뗀 뒤 **본문 행이 1개 이하**면 퇴화 (논리 열 조건을
                      쓰지 않는다)

토글을 하나만 켠 판정과 전부 켠 판정을 함께 낸다.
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
import canon_form_worker as F                              # noqa: E402

OUT = C.OUT


def view(table, mark0, origin0, width0, use_b):
    """서명·전폭의 두 관점. `use_b` 가 거짓이면 T1a-3 과 같다."""
    if use_b:
        mark, origin, width, dropped = F.reduce_cols(mark0, origin0, width0)
        marks = F.bounds_of(mark, origin, width)
        sigs = [F.sig_of(mark[r], origin[r], marks)
                for r in range(len(table.rows))]
        full = {r for r in range(len(table.rows))
                if F.full_of(mark[r], origin[r], width)}
        return sigs, full, width, len(marks) - 1, dropped
    sigs = [C.signature(mark0[r], origin0[r], width0)
            for r in range(len(table.rows))]
    full = {r for r in range(len(table.rows)) if sigs[r] == [width0]}
    return sigs, full, width0, width0, 0


def decide(table, mark0, origin0, width0, a=False, b=False, c=False,
           d=False):
    """토글 조합 하나의 판정. `(분류, 뗀 행, c값, 되풀이)`."""
    sigs, full, width, logical, _ = view(table, mark0, origin0, width0, b)
    rows = list(range(len(table.rows)))
    blank = {r for r in rows if F.blank_of(table, r)}
    body = [r for r in rows if r not in full and r not in blank]

    if a:
        if not body:
            return "퇴화", rows, None, None
        keep = list(range(body[0], body[-1] + 1))
    else:
        head = 0
        while head < len(rows) and rows[head] in full:
            head += 1
        tail = 0
        while tail < len(rows) - head and rows[len(rows) - 1 - tail] in full:
            tail += 1
        keep = rows[head:len(rows) - tail]
    cut = [r for r in rows if r not in set(keep)]

    inner = [r for r in keep if r in set(body)] if a else keep
    if d:
        if len([r for r in keep if r in set(body)]) <= 1:
            return "퇴화", cut, None, None
    else:
        if len(keep) <= 1 or _grid.width(table, keep) <= 1:
            return "퇴화", cut, None, None
    if not inner:
        return "퇴화", cut, None, None

    seq = [tuple(sigs[r]) for r in inner]
    change = sum(1 for n in range(1, len(seq)) if seq[n] != seq[n - 1])
    groups = F.runs_of(seq)
    seen, repeat = {}, False
    for value, _n in groups:
        seen[value] = seen.get(value, 0) + 1
        if seen[value] >= 2:
            repeat = True
    if change <= 1 or (c and repeat):
        return "레코드 후보", cut, change, repeat
    return "서식 후보", cut, change, repeat


def flow_of(table, mark0, origin0, width0):
    sigs, full, width, logical, dropped = view(table, mark0, origin0,
                                               width0, True)
    rows = list(range(len(table.rows)))
    blank = {r for r in rows if F.blank_of(table, r)}
    body = [r for r in rows if r not in full and r not in blank]
    keep = list(range(body[0], body[-1] + 1)) if body else []
    name, order, flow = {}, [], []
    for r in keep:
        if r in full:
            here = "[전폭]"
        elif r in blank:
            here = "[빈]"
        else:
            key = tuple(sigs[r])
            if key not in name:
                name[key] = (chr(ord("A") + len(order)) if len(order) < 26
                             else "Z%d" % (len(order) - 25))
                order.append(key)
            here = name[key]
        flow.append(here)
    return (" ".join(a if n == 1 else "%s×%d" % (a, n)
                     for a, n in F.runs_of(flow)),
            ["%s=%s" % (name[k], list(k)) for k in order], logical, dropped)


def main():
    src = sys.argv[1]
    stem = os.path.basename(src)[:-len(".docx")]
    got = {"src": os.path.basename(src),
           "golden": os.path.exists(os.path.join(ROOT, "00_test",
                                                 stem + ".golden.md"))}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        mark0, origin0, width0, note, bad = C.build(table)
        item = {"path": label.path, "d1": label.kind, "rows": len(table.rows),
                "bad": bad[:3], "width": width0}
        if bad:
            got["tables"].append(item)
            continue
        base = decide(table, mark0, origin0, width0)
        final = decide(table, mark0, origin0, width0, True, True, True, True)
        only = {}
        for key in ("a", "b", "c", "d"):
            only[key] = decide(table, mark0, origin0, width0,
                               **{key: True})[0]
        flow, book, logical, dropped = flow_of(table, mark0, origin0, width0)
        sigs, full, _w, _l, _d = view(table, mark0, origin0, width0, True)
        item.update({"base": base[0], "kind": final[0], "cut": final[1],
                     "cprime": final[2], "repeat": final[3], "only": only,
                     "flow": flow, "book": book, "logical": logical,
                     "dropped": dropped, "dots": sum(line.count(OUT)
                                                     for line in mark0),
                     "full": sorted(full),
                     "blank": sorted(r for r in range(len(table.rows))
                                     if F.blank_of(table, r))})
        roles = tuple(label.roles or ())
        plan = {}
        if label.kind == "data" and len(roles) == len(table.rows):
            plan = materialize._plan(table, roles)
        a4 = set()
        for key in ("r1_cut", "r1_drop"):
            a4 |= {int(x) for x in plan.get(key, "").split(",") if x}
        item["a4"] = sorted(a4)
        item["a4_scope"] = label.kind == "data"
        item["edge_text"] = [
            (r, C.cell_text(table.rows[r].cells[0]).strip()[:60]
             if table.rows[r].cells else "")
            for r in final[1]]
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
