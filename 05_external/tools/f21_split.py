# -*- coding: utf-8 -*-
"""F-21 — 되풀이를 **부분 병합**과 **전폭 병합**으로 가른다. 측정 전용.

    python3 05_external/tools/f21_split.py <경로...>

되풀이에는 두 갈래가 있고 **하나는 의도된 규칙이다.**

    부분 병합  ℓ < 전폭   `emitter.md` §2-6 이 **채우라고** 정했다 —
                          `| 사용 압력 | 0.1 MPa | 0.1 MPa | 0.1 MPa |`
                          처럼 채워야 행마다 완결된 레코드가 된다
    전폭 병합  ℓ = 전폭   **F-21** 이다. 채워 줄 다른 열이 없으므로 같은
                          글자가 열 수만큼 반복된다

`lower._segment`(Q-90c 전 `emit._segment`)가 `r1_keep` 행의 칸을 `[첫 칸] +
["" …]` 으로 비운다 (D-48 규칙 3). 그 행은 되풀이하지 않는다. **그 규칙이 닿지 않는 자리**를 찾는 것이
이 측정의 목적이다.

`_plan` 은 `D1` 이 `data` 인 표에만 걸린다 (`materialize._split_full` 이
`data` 표에만 부른다). 그래서
`key_value`·`grid`·퇴화 표의 전폭 행은 그 규칙 밖이다 — 다만 그 셋은 표를
풀어 칸을 블록으로 내므로 되풀이가 생기지 않는다. 그것도 함께 센다.

## **전폭의 정의가 둘이다** (Q-45)

    전 정의  한 칸의 ℓ 이 **표의 논리 열 수**와 같다
    새 정의  한 칸이 **그 행의 `·` 가 아닌 칸 전부**를 덮는다

`gridBefore`·`gridAfter` 로 양 끝이 행 밖(`·`)인 행은 살아 있는 칸을 전부
덮어도 표의 폭에 모자라므로 **전 정의에서 부분 병합으로 떨어진다.** 새 정의가
제품의 `canon.is_full` 과 같은 뜻이다.

**두 정의를 함께 찍는다.** 한쪽으로 덮어쓰면 옮겨지지 않은 줄이 다시 생긴다
(D-97). 새 정의는 측정 쪽 공용 함수 `fullrow` 에서 오고 그 함수는 `canon` 을
읽지 않는다. 끝에 `canon.is_full` 과의 대조표를 따로 낸다 (AGENTS §6.5).

## 이 도구가 묻지 않는 것 — **한 방향만** 센다 (AGENTS.md §6.6)

세는 것은 **더해진 글자**(`(ℓ-1) × 글자 수`)뿐이다. 글자가 출력에 **한 번도
나가지 않는 것**을 묻는 칸이 없다. 그 손실은 이 도구의 어느 갈래로도 보이지
않는다.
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
import fullrow                                              # noqa: E402

OLD = "전 정의 (ℓ = 표의 논리 열 수)"
NEW = "새 정의 (그 행의 살아 있는 칸 전부)"


def marks(plan, key):
    return {int(x) for x in plan.get(key, "").split(",") if x}


def order_of(line):
    """행의 칸을 **왼쪽부터 중복 없이**. `ir0.Cell` 은 해시할 수 없다."""
    seen, out = set(), []
    for cell in line:
        if cell is None or id(cell) in seen:
            continue
        seen.add(id(cell))
        out.append(cell)
    return out


def show(title, tally, chars, docs):
    print("## %s" % title)
    print("   %-12s %-24s %8s %10s %6s"
          % ("갈래", "출력 경로", "칸", "더한 글자", "문서"))
    for key in sorted(tally, key=lambda k: (-chars[k], k[0], k[1])):
        print("   %-12s %-24s %8d %10d %6d"
              % (key[0], key[1], tally[key], chars[key], len(docs[key])))
    print()


def f21(title, tally, chars, docs, rows):
    print("## **F-21** — 전폭 병합이 GFM 행으로 나가는 자리 · %s" % title)
    key = ("전폭 병합", "GFM 행으로 낸다")
    print("   칸 **%d** · 더한 글자 **%d자** · 문서 **%d개** · 행 %d개"
          % (tally[key], chars[key], len(docs[key]), len(rows)))
    if rows:
        print()
        print("   %-22s %-12s %4s %4s %7s  %s"
              % ("문서", "표", "행", "n", "더함", "글자"))
        for one in sorted(rows, key=lambda x: (-(x[3] - 1) * x[4], x[0],
                                               x[1], x[2]))[:12]:
            print("   %-22s %-12s r%-3d %4d %7d  %r"
                  % (one[0][:22], one[1], one[2], one[3],
                     (one[3] - 1) * one[4], one[5]))
    print()


def main(argv) -> int:
    old_t, old_c = collections.Counter(), collections.Counter()
    new_t, new_c = collections.Counter(), collections.Counter()
    old_d = collections.defaultdict(set)
    new_d = collections.defaultdict(set)
    old_rows, new_rows, moved = [], [], []
    agree = collections.Counter()
    gap = []
    read, failed = 0, []
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            failed.append(os.path.basename(src))
            continue
        read += 1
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
            # **새 정의는 공용 함수 한 곳에서 온다** (`fullrow`). 전 정의는
            # 아래에서 폭과 직접 비교해 그대로 둔다 — 두 값을 나란히 낸다
            mine = set(fullrow.full_rows(table))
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
                for cell in order_of(line):
                    span = seen[id(cell)]
                    if span < 2:
                        continue
                    text = C.cell_text(cell).strip()
                    if not text:
                        continue
                    was = "전폭 병합" if span == width else "부분 병합"
                    now = "전폭 병합" if index in mine else "부분 병합"
                    old_t[(was, kind)] += span - 1
                    old_c[(was, kind)] += (span - 1) * len(text)
                    old_d[(was, kind)].add(name)
                    new_t[(now, kind)] += span - 1
                    new_c[(now, kind)] += (span - 1) * len(text)
                    new_d[(now, kind)].add(name)
                    if was == "전폭 병합" and kind == "GFM 행으로 낸다":
                        old_rows.append((name, label.path, index, span,
                                         len(text), text[:60]))
                    if now == "전폭 병합" and kind == "GFM 행으로 낸다":
                        new_rows.append((name, label.path, index, span,
                                         len(text), text[:60]))
                    if was != now:
                        moved.append((name, label.path, index, span, width,
                                      sum(1 for c in line if c is not None),
                                      len(text),
                                      "%s × %s" % (was, kind),
                                      "%s × %s" % (now, kind), text[:40]))
            # **대조표** — 새 정의의 전폭 행과 `canon.is_full` 의 전폭 행
            theirs = set(_canon.analyze(table).full)
            agree["둘 다 전폭"] += len(mine & theirs)
            agree["새 정의만"] += len(mine - theirs)
            agree["canon 만"] += len(theirs - mine)
            for index in sorted(mine ^ theirs):
                gap.append((name, label.path, index,
                            "새 정의" if index in mine else "canon"))

    print("## 입력")
    print("   받은 경로 **%d** · 읽은 문서 **%d** · 읽지 못한 것 **%d**"
          % (len(argv), read, len(failed)))
    if failed:
        print("   읽지 못한 것: %s" % ", ".join(sorted(failed)))
    print()
    show("되풀이의 갈래 — 칸 수 · 더해진 글자 · 문서 · %s" % OLD,
         old_t, old_c, old_d)
    show("되풀이의 갈래 — 칸 수 · 더해진 글자 · 문서 · %s" % NEW,
         new_t, new_c, new_d)
    f21(OLD, old_t, old_c, old_d, old_rows)
    f21(NEW, new_t, new_c, new_d, new_rows)

    print("## 갈래가 달라진 칸 — 전 정의 → 새 정의")
    print("   칸 **%d개**" % len(moved))
    if moved:
        print()
        print("   %-26s %-12s %4s %4s %5s %5s %5s  %-34s %-34s %s"
              % ("문서", "표", "행", "n", "폭", "살아", "글자",
                 "전 갈래", "새 갈래", "글자"))
        for one in sorted(moved):
            print("   %-26s %-12s r%-3d %4d %5d %5d %5d  %-34s %-34s %r"
                  % (one[0][:26], one[1], one[2], one[3], one[4], one[5],
                     one[6], one[7], one[8], one[9]))
    print()

    print("## 전폭 **행** 대조표 — 새 정의 대 `canon.is_full`")
    for key in ("둘 다 전폭", "새 정의만", "canon 만"):
        print("   %-12s %6d행" % (key, agree[key]))
    print("   어긋난 행 **%d개**" % len(gap))
    if gap:
        print()
        print("   %-26s %-12s %4s  %s" % ("문서", "표", "행", "이쪽만"))
        for one in sorted(gap):
            print("   %-26s %-12s r%-3d  %s"
                  % (one[0][:26], one[1], one[2], one[3]))
    print()
    print("## 이 도구가 묻지 않는 것")
    print("   세는 것은 **더해진 글자**뿐이다. 글자가 출력에 **한 번도 나가지")
    print("   않는 것**을 묻는 칸이 없다 — 어느 갈래에도 그 수가 없다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
