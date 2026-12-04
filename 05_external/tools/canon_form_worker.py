# -*- coding: utf-8 -*-
"""T1a-4 — 가장자리·서명 정의 보정과 양식 판정. **측정 전용.**

보정 셋 (지시 2026-11-25)

  1 가장자리 — **본문 행**(전폭도 아니고 완전히 빈 행도 아닌 행)의
    앞뒤만 한 번 뗀다. 본문 행이 없으면 퇴화
  2 서명 단위 — 모든 행에서 `·` 인 격자 열을 폭에서 빼고, 서명을
    **논리 열**(쓰인 경계) 기준으로 센다. 전폭 행은 `·` 가 아닌 칸
    전부를 원점 하나가 덮는 행
  3 양식 판정 — c′ ≥ 2 **이고** 되풀이가 없으면 서식 후보, 그 밖은
    레코드 후보
"""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, materialize, parse                # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
import canon_worker as C                                   # noqa: E402

OUT = C.OUT


def reduce_cols(mark, origin, width):
    """**모든 행에서 `·` 인 격자 열**을 뺀다 (보정 2)."""
    keep = [c for c in range(width)
            if any(mark[r][c] != OUT for r in range(len(mark)))]
    if len(keep) == width:
        return mark, origin, width, 0
    m = [[row[c] for c in keep] for row in mark]
    o = [[row[c] for c in keep] for row in origin]
    return m, o, len(keep), width - len(keep)


def key_of(mark_row, origin_row, column):
    return ("out",) if mark_row[column] == OUT else origin_row[column]


def bounds_of(mark, origin, width):
    """논리 열 경계 — **어느 행에서든 원점이 바뀌는 자리** (보정 2)."""
    marks = {0, width}
    for r in range(len(mark)):
        for c in range(1, width):
            if key_of(mark[r], origin[r], c) != key_of(mark[r], origin[r],
                                                       c - 1):
                marks.add(c)
    return sorted(marks)


def sig_of(mark_row, origin_row, marks):
    """논리 열 단위의 행 서명. `·` 구간도 하나의 구간으로 친다."""
    out, run, key = [], 0, object()
    for index in range(len(marks) - 1):
        here = key_of(mark_row, origin_row, marks[index])
        if run and here == key:
            run += 1
        else:
            if run:
                out.append(run)
            run, key = 1, here
    if run:
        out.append(run)
    return out


def full_of(mark_row, origin_row, width):
    """전폭 행 — `·` 가 아닌 칸 **전부**를 원점 하나가 덮는다 (보정 2)."""
    live = [c for c in range(width) if mark_row[c] != OUT]
    if not live:
        return False
    first = origin_row[live[0]]
    return all(origin_row[c] == first for c in live)


def blank_of(table, index):
    """완전히 빈 행 — 글자·그림·중첩 표가 하나도 없다."""
    for cell in table.rows[index].cells:
        if C.cell_text(cell).strip() or C.pictured(cell):
            return False
        if any(isinstance(b, ir0.Table) for b in cell.blocks):
            return False
    return True


def runs_of(seq):
    """연속 구간으로 묶는다 — `[(값, 길이), …]`."""
    out = []
    for item in seq:
        if out and out[-1][0] == item:
            out[-1][1] += 1
        else:
            out.append([item, 1])
    return [(a, b) for a, b in out]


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
        mark0, origin0, width0, note, bad = C.build(table)
        item = {"path": label.path, "d1": label.kind, "rows": len(table.rows),
                "bad": bad[:3], "grid0": ["".join(x) for x in mark0]}
        if bad:
            got["tables"].append(item)
            continue
        mark, origin, width, dropped = reduce_cols(mark0, origin0, width0)
        marks = bounds_of(mark, origin, width)
        sigs = [sig_of(mark[r], origin[r], marks)
                for r in range(len(table.rows))]
        full = {r for r in range(len(table.rows))
                if full_of(mark[r], origin[r], width)}
        blank = {r for r in range(len(table.rows)) if blank_of(table, r)}
        body = [r for r in range(len(table.rows))
                if r not in full and r not in blank]

        item.update({"width": width, "dropped": dropped,
                     "logical": len(marks) - 1, "sigs": sigs,
                     "grid": ["".join(x) for x in mark],
                     "full": sorted(full), "blank": sorted(blank)})
        if not body:
            item.update({"kind": "퇴화", "why": "본문 행이 없다",
                         "cut": list(range(len(table.rows))),
                         "cprime": None, "repeat": None, "flow": "",
                         "book": []})
        else:
            keep = list(range(body[0], body[-1] + 1))
            cut = [r for r in range(len(table.rows)) if r not in keep]
            inner = [r for r in keep if r in set(body)]
            seq = [tuple(sigs[r]) for r in inner]
            cprime = sum(1 for n in range(1, len(seq))
                         if seq[n] != seq[n - 1])
            groups = runs_of(seq)
            seen = {}
            repeat = False
            for value, _ in groups:
                seen[value] = seen.get(value, 0) + 1
                if seen[value] >= 2:
                    repeat = True
            kind = ("서식 후보" if cprime >= 2 and not repeat
                    else "레코드 후보")
            # 압축 흐름 (전폭·빈 행 표시 포함)
            name, order = {}, []
            flow = []
            for r in keep:
                if r in full:
                    here = "[전폭]"
                elif r in blank:
                    here = "[빈]"
                else:
                    key = tuple(sigs[r])
                    if key not in name:
                        name[key] = (chr(ord("A") + len(order))
                                     if len(order) < 26
                                     else "Z%d" % (len(order) - 25))
                        order.append(key)
                    here = name[key]
                flow.append(here)
            item.update({"kind": kind, "why": "", "cut": cut,
                         "cprime": cprime, "repeat": repeat,
                         "flow": " ".join(a if b == 1 else "%s×%d" % (a, b)
                                          for a, b in runs_of(flow)),
                         "book": ["%s=%s" % (name[k], list(k))
                                  for k in order]})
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
