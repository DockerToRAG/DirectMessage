# -*- coding: utf-8 -*-
"""F-21 — 되풀이를 **부분 병합**과 **전폭 병합**으로 가른다. 측정 전용.

    python3 05_external/tools/f21_split.py <경로...>

되풀이에는 두 갈래가 있고 **하나는 의도된 규칙이다.**

    부분 병합  ℓ < 격자 폭   `emitter.md` §2-6 이 **채우라고** 정했다 —
                             `| 사용 압력 | 0.1 MPa | 0.1 MPa | 0.1 MPa |`
                             처럼 채워야 행마다 완결된 레코드가 된다
    전폭 병합  ℓ = 격자 폭   **F-21** 이다. 채워 줄 다른 열이 없으므로 같은
                             글자가 열 수만큼 반복된다

`emit._segment` 가 `r1_keep` 행의 칸을 `[첫 칸] + ["" …]` 으로 비운다 (D-48
규칙 3). 그 행은 되풀이하지 않는다. **그 규칙이 닿지 않는 자리**를 찾는 것이
이 측정의 목적이다.

`_plan` 은 `D1` 이 `data` 인 표에만 걸린다 (`materialize.py:488`). 그래서
`key_value`·`grid`·퇴화 표의 전폭 행은 그 규칙 밖이다 — 다만 그 셋은 표를
풀어 칸을 블록으로 내므로 되풀이가 생기지 않는다. 그것도 함께 센다.
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                         # noqa: E402
from word2md import grid as _grid                           # noqa: E402
from word2md import materialize, parse                      # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import canon_worker as C                                    # noqa: E402


def marks(plan, key):
    return {int(x) for x in plan.get(key, "").split(",") if x}


def main(argv) -> int:
    tally, chars = collections.Counter(), collections.Counter()
    rows = []
    docs = collections.defaultdict(set)
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            continue
        name = os.path.basename(src)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None:
                continue
            once, stop = set(), set()
            if label.kind == "data":
                edge = set(label.edge or ())
                full = set(label.full or ())
                if edge or full:
                    plan = materialize._plan(table, edge, full)
                    once = marks(plan, "r1_keep")
                    stop = marks(plan, "r1_cut") | marks(plan, "r1_drop")
            layout = _grid.layout(table)
            width = len(layout[0]) if layout else 0
            for index, line in enumerate(layout):
                if label.kind != "data":
                    kind = "표를 푼다 (%s)" % label.kind
                elif index in stop:
                    kind = "꺼냈다 (r1_cut·drop)"
                elif index in once:
                    kind = "한 번만 낸다 (r1_keep)"
                else:
                    kind = "GFM 행으로 낸다"
                seen = collections.Counter(id(c) for c in line
                                           if c is not None)
                # `ir0.Cell` 은 `props` 가 dict 라 **해시할 수 없다.**
                # `id` 로 중복을 제거한다
                order, mark = [], set()
                for cell in line:
                    if cell is None or id(cell) in mark:
                        continue
                    mark.add(id(cell))
                    order.append(cell)
                for cell in order:
                    span = seen[id(cell)]
                    if span < 2:
                        continue
                    text = C.cell_text(cell).strip()
                    if not text:
                        continue
                    where = "전폭 병합" if span == width else "부분 병합"
                    key = (where, kind)
                    tally[key] += span - 1
                    chars[key] += (span - 1) * len(text)
                    docs[key].add(name)
                    if where == "전폭 병합" and kind == "GFM 행으로 낸다":
                        rows.append((name, label.path, index, span,
                                     len(text), text[:60]))
    print("## 되풀이의 갈래 — 칸 수 · 더해진 글자 · 문서")
    print("   %-12s %-24s %8s %10s %6s"
          % ("갈래", "출력 경로", "칸", "더한 글자", "문서"))
    for key in sorted(tally, key=lambda k: -chars[k]):
        print("   %-12s %-24s %8d %10d %6d"
              % (key[0], key[1], tally[key], chars[key], len(docs[key])))
    print()
    print("## **F-21** — 전폭 병합이 GFM 행으로 나가는 자리")
    key = ("전폭 병합", "GFM 행으로 낸다")
    print("   칸 **%d** · 더한 글자 **%d자** · 문서 **%d개** · 행 %d개"
          % (tally[key], chars[key], len(docs[key]), len(rows)))
    if rows:
        print()
        print("   %-22s %-12s %4s %4s %7s  %s"
              % ("문서", "표", "행", "n", "더함", "글자"))
        for one in sorted(rows, key=lambda x: -(x[3] - 1) * x[4])[:12]:
            print("   %-22s %-12s r%-3d %4d %7d  %r"
                  % (one[0][:22], one[1], one[2], one[3],
                     (one[3] - 1) * one[4], one[5]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
