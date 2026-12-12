# -*- coding: utf-8 -*-
"""F-21 — 전폭 병합 행의 값이 두 벌로 나오는 자리를 **지금 코드로** 다시 잰다.

    python3 05_external/tools/f21_dup.py <경로...>

F-21 의 기록(318행 · 44문서 · +59,388자)은 **D-39(논리 열)·D-48(사이에서
자르지 않고 글자를 한 번만 낸다) 이전**의 측정이다. 그 뒤 `emit.py` 의
`_grid` 가 `grid.layout` 으로 옮겨 가고 `_segment` 가 `r1_keep` 행의 칸을
`[첫 칸] + ["" …]` 으로 비우게 됐다. **무엇이 남았는지** 를 다시 센다.

## 세는 법

표마다 **전폭 행**(`canon` 의 `full`, 내용 있는 행)을 찾고, 그 행의 글자가
그 표의 **출력 블록**에 몇 번 나오는지 센다. `emit._group` 과
`emit._data_table` 을 감싸 표의 출력만 집는다 (U-1 과 같은 방법).

되풀이 수 `n ≥ 2` 이면 `(n-1) × 글자` 가 **더해진 글자**다.

## 세는 갈래 — **중복 쪽만** (AGENTS.md §6.6)

2번 이상(중복)은 센다. 0번(손실)과 1번은 **세지 않는다** — 같은 자리에서
글자가 한 번도 나가지 않아도 이 도구의 어느 칸에도 나타나지 않는다. 이
도구의 수로 말할 수 있는 것은 중복뿐이다.
"""
from __future__ import annotations

import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                         # noqa: E402
from word2md import emit, materialize, parse                # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

# **Q-90c 부터 이 계측은 눈이 먼다 — 멈춘다.** 제품이 표를 ℓ(`lower._table`)
# 에서 구조 노드로 내리고 `emit._group` 이 없어졌다. 바꿔 끼우면 아무도 부르지
# 않는 이름을 하나 더할 뿐이라 표의 출력을 하나도 못 집으면서 오류를 내지
# 않는다. 새 자리를 가로채게 고치면 값을 다시 내야 하므로 고치지 않는다
# (Q-90c 카드 §3-3)
try:
    from word2md import lower as _lower                     # noqa: E402
except ImportError:                                         # Q-90a 이전 제품
    _lower = None
if _lower is not None and hasattr(_lower, "_table"):
    raise SystemExit(
        "f21_dup 멈춤 — 표가 `lower._table` 에서 구조 노드로 내려가고 "
        "`emit._group` 을 지나지 않는다 (Q-90c). 그 입구를 감싸 표의 출력 "
        "줄을 집는 이 도구는 표를 하나도 못 본다")


def row_text(table, index):
    out = []
    for cell in table.rows[index].cells:
        for block in cell.blocks:
            text = getattr(block, "text", "")
            if text and text.strip():
                out.append(text.strip())
    return " ".join(out)


def main(argv) -> int:
    tally = collections.Counter()
    rows, docs = [], set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
            result = materialize.apply(labels.refined, labels.tables,
                                       walk.tables(doc),
                                       pages=labels.pages1)
        except BaseException:                               # noqa: BLE001
            continue
        got = {}
        plain = emit._group

        def wrapped(node, pen, depth=0, _plain=plain, _got=got):
            out = _plain(node, pen, depth)
            if node.kind == "table":
                _got[node.head] = list(out)
            return out
        emit._group = wrapped
        try:
            emit.render(doc, labels, result)
        finally:
            emit._group = plain
        name = os.path.basename(src)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None or label.path not in got:
                continue
            # **한 출력 줄 안에서** 같은 칸이 반복되는지 본다.
            # 표 전체에서 부분 문자열을 세면 짧은 글자가 우연히 맞는다
            # (실측: `Name:` 이 한 표에 11곳)
            for line in got[label.path]:
                if not line.startswith("| "):
                    continue
                for one in line.split("\n"):
                    if not one.startswith("| "):
                        continue
                    cells = [c.strip() for c in one.strip().strip("|")
                             .split(" | ")]
                    if set(cells) <= {"---", ":---:", ""}:
                        continue
                    seen = collections.Counter(c for c in cells if c)
                    for text, count in seen.items():
                        if count < 2 or len(text) < 3:
                            continue
                        tally["되풀이 칸"] += count - 1
                        tally["더해진 글자"] += (count - 1) * len(text)
                        docs.add(name)
                        rows.append((name, label.path, label.kind, -1,
                                     count, len(text), text[:60]))
    print("## 지금 코드에서 **한 출력 줄 안에** 같은 칸이 반복되는 자리")
    print("   되풀이 칸 **%d칸 · %d문서** · 더해진 글자 **%d자**"
          % (tally["되풀이 칸"], len(docs), tally["더해진 글자"]))
    print()
    print("## D1 라벨별")
    kinds = collections.Counter(r[2] for r in rows)
    chars = collections.Counter()
    for r in rows:
        chars[r[2]] += (r[4] - 1) * r[5]
    print("   %-16s %6s %10s" % ("D1", "행", "더한 글자"))
    for kind in sorted(kinds):
        print("   %-16s %6d %10d" % (kind, kinds[kind], chars[kind]))
    print()
    print("## 한 줄 안의 되풀이 수 분포")
    print("   %s" % dict(sorted(collections.Counter(r[4] for r
                                                    in rows).items())))
    print()
    print("## 더한 글자가 큰 행 (상위 12)")
    print("   %-22s %-12s %-12s %4s %7s  %s"
          % ("문서", "표", "D1", "n", "더함", "글자"))
    for r in sorted(rows, key=lambda x: -(x[4] - 1) * x[5])[:12]:
        print("   %-22s %-12s %-12s %4d %7d  %r"
              % (r[0][:22], r[1], r[2], r[4], (r[4] - 1) * r[5], r[6]))
    with open(os.path.join(ROOT, "05_external", "results",
                           "F21_dup.json"), "w", encoding="utf-8") as fp:
        json.dump(rows, fp, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
