# -*- coding: utf-8 -*-
"""R1…R4 스케치 출력을 **현재 출력과 나란히** 낸다. 검토용이다.

기준은 `TABLE_STAGE1_CRITERION.md` 이고, 측정값은 `table_stage1.py` 가
낸다. 이 파일은 **사람이 읽을 사례**를 만든다 — 채택 조건 (a)(R2 발화 전수
검토)와 (c)(우리 코퍼스 사례)가 원문을 요구하기 때문이다.

행 단위 풀기(R2)의 이음말은 **공백**이다. 새로 정하지 않았다 — `key_value`
표의 행 묶음을 Emit 이 이미 공백으로 잇는다 (`emit.py:660` `" ".join`).

    python3 05_external/tools/table_stage1_sketch.py <경로> [표경로...]
"""

from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, parse                            # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

sys.path.insert(0, HERE)
import table_stage1_worker as W                             # noqa: E402,E402


def gfm(lines):
    return ["| " + " | ".join(c.replace("|", "\\|").replace("\n", "<br>")
                              for c in row) + " |" for row in lines]


def current(table):
    grid = emit._grid(table)
    rows = [["" if c is None else W.cell_text(c).strip() for c in line]
            for line in grid]
    if not rows:
        return []
    out = gfm(rows[:1]) + ["| " + " | ".join("---" for _ in rows[0]) + " |"]
    return out + gfm(rows[1:])


def sketch(table):
    rows, width, _, _ = W.coords(table)
    full = {i for i, r in enumerate(rows)
            if len(r["cells"]) == 1 and r["cells"][0][0] == 0
            and r["cells"][0][1] == width and width > 0}
    out, run = [], []

    def flush(cols):
        if not cols:
            return
        live = [i for i in cols if not rows[i]["empty"]]
        if not live:
            return
        marks = sorted({b for i in live for (s, e, _) in rows[i]["cells"]
                        for b in (s, e)})
        index = {b: n for n, b in enumerate(marks)}
        ncol = len(marks) - 1
        sigs = {}
        for i in live:
            sigs[i] = tuple((index[s], index[e])
                            for (s, e, _) in rows[i]["cells"])
        tally = collections.Counter(sigs.values())
        if not any(v >= 2 for v in tally.values()):          # R2
            for i in live:
                text = " ".join(W.cell_text(c).strip()
                                for (_, _, c) in rows[i]["cells"]
                                if W.cell_text(c).strip())
                if text:
                    out.append(text)
            return
        best = max(tally.values())
        body_sig = next(sigs[i] for i in live if tally[sigs[i]] == best)
        head = 0
        for i in live:
            if W.heady(rows[i]["row"]):
                head += 1
            else:
                break
        if head == 0:
            cells = rows[live[0]]["cells"]
            if (len(cells) >= 2 and W.cell_empty(cells[0][2])
                    and all(not W.cell_empty(c) for (_, _, c) in cells[1:])):
                head = 1
        tail = 0
        for n in range(len(live) - 1, head - 1, -1):
            if sigs[live[n]] != body_sig:
                tail += 1
            else:
                break

        def spread(i, above):
            """R4 — 논리 폭만큼 채운다. 세로 병합은 글자만."""
            line = [None] * ncol
            for (s, e, cell) in rows[i]["cells"]:
                text = W.cell_text(cell).strip()
                if cell.v_merge == "continue":
                    text = "" if above is None else (
                        above[index[s]] if index[s] < len(above) else "")
                    if W.has_picture(cell.blocks):
                        text = ""
                for col in range(index[s], min(index[e], ncol)):
                    line[col] = text
            return ["" if c is None else c for c in line]

        grid, above = [], None
        for i in live:
            above = spread(i, above)
            grid.append(above)
        heads, body = grid[:head], grid[head:len(grid) - tail]
        tails = grid[len(grid) - tail:] if tail else []
        if heads:
            merged = [" - ".join(dict.fromkeys(h[c] for h in heads if h[c]))
                      for c in range(ncol)]
        else:
            merged = ["" for _ in range(ncol)]
        out.extend(gfm([merged]))
        out.append("| " + " | ".join("---" for _ in range(ncol)) + " |")
        out.extend(gfm(body))
        for line in tails:
            text = " ".join(dict.fromkeys(c for c in line if c))
            if text:
                out.append(text)

    for i in range(len(rows)):
        if i in full:
            flush(run)
            run = []
            if not rows[i]["empty"]:                          # R1
                out.append(W.cell_text(rows[i]["cells"][0][2]).strip())
            continue
        run.append(i)
    flush(run)
    return out


def main(argv) -> int:
    src, want = argv[0], set(argv[1:])
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    by_path = {s.path: s.table for s in walk.tables(doc)}
    for label in labels.tables:
        if label.kind != "data":
            continue
        if want and label.path not in want:
            continue
        table = by_path.get(label.path)
        if table is None:
            continue
        print("=" * 72)
        print("%s  %s  (%s)" % (os.path.basename(src), label.path,
                                label.evidence))
        print("-- 현재 --")
        for line in current(table):
            print(line[:400])
        print("-- R1…R4 --")
        for line in sketch(table):
            print(line[:400])
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
