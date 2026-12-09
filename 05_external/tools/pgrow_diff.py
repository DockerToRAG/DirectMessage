# -*- coding: utf-8 -*-
"""PG-ROW-DIFF — `pgrow.py --dump` 두 벌을 견준다 (G3 · Q-82). 측정 전용.

    python3 05_external/tools/pgrow_diff.py <전.txt> <후.txt>

`pgrow.py` 의 덤프는 두 꼴이다.

    H <문서>|<경로>|<page>|<원천…>      머리 경계 (`inside == 0`)
    L <문서>|<경로>|<page>|<span0>|<span1>|<source>

## 묻는 것 — **쪽을 여는 자리가 밀리지 않았는가** (카드 G3)

    ① 머리 경계의 **자리와 원천**이 그대로인가      (전에만 / 후에만 **둘 다**)
    ② 블록 라벨의 **자리**가 그대로인가
    ③ `page` 와 `span0` 은 **여는 쪽**이다 — 둘이 서로 같은가
    ④ 바뀐 값은 어느 쪽으로 움직였는가              (내려감 / 올라감 **둘 다**)

①② 가 어긋나면 쪽을 여는 블록이 **달라진** 것이고 `[Page_n]` 이 전부
밀린다. ④ 에서 **올라간 줄이 하나라도 있으면** 묶는 일이 쪽을 더한 것이므로
멈출 자리다 — 묶음은 **덜 세는** 쪽으로만 움직여야 한다.

한 방향만 세지 않는다 (`AGENTS.md` §6.6).
"""
from __future__ import annotations

import collections
import sys


def load(path):
    head, label = {}, {}
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            kind, _, rest = line.partition(" ")
            part = rest.split("|")
            if kind == "H":
                doc, block, page, sources = part[0], part[1], int(part[2]), \
                    part[3] if len(part) > 3 else ""
                head[(doc, block)] = (page, sources)
            elif kind == "L":
                doc, path_, page = part[0], part[1], int(part[2])
                label[(doc, path_)] = (page, int(part[3]), int(part[4]),
                                       part[5])
    return head, label


def _both(name, before, after):
    """집합 비교를 **양방향으로** 찍는다."""
    only_before = sorted(set(before) - set(after))
    only_after = sorted(set(after) - set(before))
    print("   %s — 전에만 %d · 후에만 %d"
          % (name, len(only_before), len(only_after)))
    for tag, rows in (("전에만", only_before), ("후에만", only_after)):
        for key in rows[:6]:
            print("      %s %s" % (tag, "|".join(key)))
    return len(only_before) + len(only_after)


def main(argv) -> int:
    if len(argv) != 2:
        print(__doc__.strip().split("\n")[2])
        return 1
    before_head, before_label = load(argv[0])
    after_head, after_label = load(argv[1])
    print("# PG-ROW-DIFF")
    print("   전 %s — 머리 %d · 라벨 %d"
          % (argv[0], len(before_head), len(before_label)))
    print("   후 %s — 머리 %d · 라벨 %d"
          % (argv[1], len(after_head), len(after_label)))
    print()
    print("## ① 머리 경계의 자리")
    moved = _both("자리 (문서, 블록)", before_head, after_head)
    same = [k for k in before_head if k in after_head]
    src_gap = [k for k in same if before_head[k][1] != after_head[k][1]]
    print("   원천이 바뀐 자리 %d" % len(src_gap))
    for key in src_gap[:6]:
        print("      %s|%s  %s → %s" % (key[0], key[1],
                                        before_head[key][1],
                                        after_head[key][1]))
    print()
    print("## ② 블록 라벨의 자리")
    moved += _both("자리 (문서, 경로)", before_label, after_label)
    print()
    print("## ③ `page` 와 `span0` (둘 다 여는 쪽이다)")
    for tag, got in (("전", before_label), ("후", after_label)):
        off = [k for k, v in got.items() if v[0] != v[1]]
        print("   %s — 어긋난 라벨 %d" % (tag, len(off)))
    print()
    print("## ④ 값이 움직인 방향 (**양방향**)")
    rows = [(k, before_head[k][0], after_head[k][0])
            for k in same if before_head[k][0] != after_head[k][0]]
    down = [r for r in rows if r[2] < r[1]]
    up = [r for r in rows if r[2] > r[1]]
    print("   머리 경계의 page — 바뀐 줄 %d (내려감 %d · **올라감 %d**) · "
          "바뀐 문서 %d"
          % (len(rows), len(down), len(up),
             len({r[0][0] for r in rows})))
    keys = [k for k in before_label if k in after_label]
    for index, name in ((0, "page"), (1, "span0"), (2, "span1")):
        moves = [(k, before_label[k][index], after_label[k][index])
                 for k in keys
                 if before_label[k][index] != after_label[k][index]]
        print("   라벨 %-6s — 바뀐 줄 %d (내려감 %d · **올라감 %d**) · "
              "바뀐 문서 %d · 내려간 합 %d"
              % (name, len(moves),
                 sum(1 for m in moves if m[2] < m[1]),
                 sum(1 for m in moves if m[2] > m[1]),
                 len({m[0][0] for m in moves}),
                 sum(m[1] - m[2] for m in moves if m[2] < m[1])))
    print()
    print("## 문서별 마지막 쪽 (바뀐 문서만)")
    last_before = collections.Counter()
    last_after = collections.Counter()
    for (doc, _), value in before_label.items():
        last_before[doc] = max(last_before[doc], value[0])
    for (doc, _), value in after_label.items():
        last_after[doc] = max(last_after[doc], value[0])
    gap = sorted((d for d in last_before
                  if last_before[d] != last_after.get(d)),
                 key=lambda d: last_after.get(d, 0) - last_before[d])
    print("   %-44s %6s %6s %6s" % ("문서", "전", "후", "차"))
    for doc in gap:
        print("   %-44s %6d %6d %+6d"
              % (doc[:44], last_before[doc], last_after[doc],
                 last_after[doc] - last_before[doc]))
    print("   바뀐 문서 %d · 차 합 %+d"
          % (len(gap), sum(last_after[d] - last_before[d] for d in gap)))
    print()
    print("## 쪽이 그대로인 문서에서 값이 움직였는가")
    still = {d for d in last_before if last_before[d] == last_after.get(d)}
    noise = [k for k in keys
             if k[0] in still and before_label[k] != after_label[k]]
    print("   마지막 쪽이 그대로인 문서 %d · 그 안에서 바뀐 라벨 %d"
          % (len(still), len(noise)))
    for key in noise[:6]:
        print("      %s|%s %s → %s" % (key[0], key[1],
                                       before_label[key], after_label[key]))
    return 0 if not moved else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
