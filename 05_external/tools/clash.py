# -*- coding: utf-8 -*-
"""T1b-0 §4 후속 — 테두리 **충돌**을 가중치 비교로 가른다. 측정 전용.

    python3 05_external/tools/clash.py <경로...>

## 규칙의 출처를 먼저 적는다

`01_requirements.md` RQ-RD-06 은 **층 합성**만 정하고 칸 사이 경계의 충돌
규칙이 없다. 저장소 어디에도 테두리 **가중치 비교**가 적혀 있지 않다
(`grep 가중치|weight|ECMA` 로 확인했다 — 들여쓰기(`13_indent_quote.md`)와
조건부 서식 우선 두 건뿐이다). AGENTS.md §2 가 네트워크를 금지하므로
**ECMA-376 원문을 읽어 확인하지 못했다.**

그래서 이 측정이 쓰는 규칙을 **글자로 적어 둔다.** 아래가 전부다.

    ① `none`·`nil`·미선언 → 무게가 없다. **어떤 실선에도 진다**
    ② 둘 다 실선 → `sz` 가 **큰** 쪽이 이긴다
    ③ `sz` 가 같고 종류가 다르면 **가르지 못한다** — 그 건수를 따로 센다
       (종류 우선의 순서가 저장소에 없다)
    ④ 종류도 같으면 뒤의 층(칸)

①이 핵심이다. 우리가 센 "어긋난 구간" 은 **한쪽이 선이고 다른 쪽이 없음**인
경우이므로, ①만으로 **항상 선 쪽이 이긴다** — 즉 `OR` 과 같은 결과다. 이것은
측정으로 확인할 사실이기도 하고 ①에서 바로 따라오는 결론이기도 하다.

`sz` 가 서로 다른 **실선 대 실선**은 선/없음을 바꾸지 않으므로 `OR`·`AND`
어느 쪽도 건드리지 않는다. 다만 **어느 값이 그려지는가**를 바꾸므로 따로 센다.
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
from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import blayer                                               # noqa: E402


def weight(value):
    if value is None or value["val"] in blayer.BLANK:
        return -1
    try:
        return int(value["sz"] or 0)
    except ValueError:
        return 0


def pick(one, two):
    """가중치 비교의 승자. `(승자, 사유)`."""
    a, b = weight(one[0]), weight(two[0])
    if a != b:
        return ((one, "무게 %d > %d" % (a, b)) if a > b
                else (two, "무게 %d > %d" % (b, a)))
    if one[0] is None or two[0] is None:
        return ((one, "한쪽만 선언") if one[0] is not None
                else (two, "한쪽만 선언"))
    if one[0]["val"] != two[0]["val"]:
        return (None, "무게 같고 종류 다름 — 가르지 못한다")
    order = {"스타일": 0, "스타일 조건부": 1, "표": 2, "칸": 3}
    return ((one if order.get(one[1], 0) >= order.get(two[1], 0) else two),
            "뒤의 층")


def sides(layer, kind, r, c):
    """그 구간을 맞댄 두 쪽의 `(값, 층, 종류)`. 없으면 `None`."""
    if kind == "V":
        left = layer.origin[r][c - 1] if c > 0 else None
        right = layer.origin[r][c] if c < layer.width else None
        if 0 < c < layer.width and left is not None and left == right:
            return None
        one = layer._stack(left, "right") if left is not None else None
        two = layer._stack(right, "left") if right is not None else None
    else:
        up = layer.origin[r - 1][c] if r > 0 else None
        down = layer.origin[r][c] if r < layer.rows else None
        if 0 < r < layer.rows and up is not None and up == down:
            return None
        one = layer._stack(up, "bottom") if up is not None else None
        two = layer._stack(down, "top") if down is not None else None
    if one is None or two is None:
        return None
    if one[0] is None or two[0] is None:
        return None
    return one, two


def main(argv) -> int:
    tally = collections.Counter()
    agree = collections.Counter()
    show = []
    docs = set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            continue
        sheet = blayer.styles(src)
        sites = {s.path: s.table for s in walk.tables(doc)}
        for label in labels.tables:
            table = sites.get(label.path)
            if table is None:
                continue
            layer = blayer.Layer(table, sheet, mode="or")
            tight = blayer.Layer(table, sheet, mode="and")
            for kind, span in (("V", [(r, c) for r in range(layer.rows)
                                      for c in range(layer.width + 1)]),
                               ("H", [(r, c) for r in range(layer.rows + 1)
                                      for c in range(layer.width)])):
                for r, c in span:
                    got = sides(layer, kind, r, c)
                    if got is None:
                        continue
                    one, two = got
                    blank = [one[0]["val"] in blayer.BLANK,
                             two[0]["val"] in blayer.BLANK]
                    if blank[0] != blank[1]:
                        tally["선 대 없음"] += 1
                        docs.add(src)
                        winner, _why = pick(one, two)
                        lit = (winner is not None
                               and winner[0]["val"] not in blayer.BLANK)
                        box = layer.H if kind == "H" else layer.V
                        now = box[(r, c)][0] == blayer.LINE
                        hard = tight.H if kind == "H" else tight.V
                        strict = hard[(r, c)][0] == blayer.LINE
                        agree["무게 = OR" if lit == now else "무게 ≠ OR"] += 1
                        agree["무게 = AND" if lit == strict
                              else "무게 ≠ AND"] += 1
                        if len(show) < 6:
                            show.append((os.path.basename(src)[:14],
                                         label.path, kind, r, c,
                                         one[0]["val"], one[0]["sz"],
                                         two[0]["val"], two[0]["sz"],
                                         "선" if lit else "없음"))
                    elif not blank[0] and not blank[1]:
                        if (one[0]["val"], one[0]["sz"]) == (two[0]["val"],
                                                             two[0]["sz"]):
                            tally["실선 대 실선 · 같다"] += 1
                            continue
                        tally["실선 대 실선 · 다르다"] += 1
                        if one[0]["sz"] != two[0]["sz"]:
                            tally["   그중 무게가 다르다"] += 1
                        else:
                            tally["   그중 무게는 같고 종류만 다르다"] += 1
                        winner, why = pick(one, two)
                        if winner is None:
                            tally["   가르지 못한다"] += 1
                            continue
                        box = layer.H if kind == "H" else layer.V
                        here = box[(r, c)]
                        same = (here[0] == blayer.LINE
                                and here[3]["val"] == winner[0]["val"]
                                and here[3]["sz"] == winner[0]["sz"])
                        tally["   지금 층의 선택과 같다" if same
                              else "   지금 층의 선택과 다르다"] += 1
                    else:
                        tally["없음 대 없음"] += 1
    print("## 구간의 충돌 분해")
    for key in ("선 대 없음", "실선 대 실선 · 다르다",
                "   그중 무게가 다르다",
                "   그중 무게는 같고 종류만 다르다", "   가르지 못한다",
                "   지금 층의 선택과 같다", "   지금 층의 선택과 다르다",
                "실선 대 실선 · 같다", "없음 대 없음"):
        print("   %-34s %7d" % (key, tally[key]))
    print()
    print("## `선 대 없음` 에서 가중치 비교의 결과")
    for key in ("무게 = OR", "무게 ≠ OR", "무게 = AND", "무게 ≠ AND"):
        print("   %-14s %7d" % (key, agree[key]))
    print()
    print("## 예시")
    print("   %-14s %-10s %-4s %-6s %-14s %-14s %s"
          % ("문서", "표", "구간", "자리", "한쪽", "다른쪽", "무게 승자"))
    for row in show:
        print("   %-14s %-10s %-4s r%-2dc%-2d %-14s %-14s %s"
              % (row[0], row[1], row[2], row[3], row[4],
                 "%s/%s" % (row[5] or "-", row[6] or "-"),
                 "%s/%s" % (row[7] or "-", row[8] or "-"), row[9]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
