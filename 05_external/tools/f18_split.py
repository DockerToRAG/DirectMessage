# -*- coding: utf-8 -*-
"""F-18 — 문단이 **직접 선언한** `outlineLvl` 의 불일치를 가른다. 측정 전용.

    python3 05_external/tools/f18_split.py <경로...>

F-18: `declared_tier` 가 `para.outline` 을 **가장 먼저** 본다. 외부+우리
314문서에서 문단 직접 선언이 184개 · 41문서이고 그중 **109개(59.2%)** 가 추론
경로의 판정과 어긋난다.

## 가르는 축 셋

    ① `outlineLvl` 값별 분포       특히 **9 = 본문 수준**이다
                                   (ECMA-376 `ST_DecimalNumber` 0~8 이 제목
                                   1~9 이고 **9 가 "제목 아님"** 이다)
    ② 어긋나는 방향                 선언이 추론보다 **높은 제목**(값이 작다)인가
                                   **낮은 제목**인가, 아니면 추론이 **제목이
                                   아니라고** 하는가
    ③ 예시

## 불일치의 뜻

`declared_tier` 가 선언을 쓰면 그 문단은 **제목이 된다** (경로가 `declared`).
추론 경로(`is_candidate` → `inferred_tier`)는 그 문단을 보지도 않는다 — 선언이
먼저 끝내기 때문이다. 그래서 "추론이 무엇이라고 말할 것이었나" 를 알려면
**추론 경로만 따로 돌려야** 한다. `headings.label(declared=False)` 가 그
자리다 (그 인자가 그래서 있다).
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                   # noqa: E402
from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline, stats as _stats, walk     # noqa: E402


def sites_of(doc):
    """`pipeline` 과 **같은 자리**를 쓴다 — `walk.Site` 를 그대로 넘긴다.

    `_outside_box` 가 D3 의 분모다 (D-53). 그것을 베끼지 않고 그대로 부른다.
    """
    return pipeline._outside_box(walk.paragraphs(doc) + walk.parts(doc))


def main(argv) -> int:
    tally = collections.Counter()
    levels = collections.Counter()
    ways = collections.Counter()
    rows, docs = [], set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                               # noqa: BLE001
            continue
        name = os.path.basename(src)
        got = {s.path: s for s in walk.paragraphs(doc) + walk.parts(doc)}
        direct = {path: site.para.outline for path, site in got.items()
                  if site.para.outline is not None}
        if not direct:
            continue
        docs.add(name)
        # **추론 경로만** 돌린다 — 선언이 먼저 끝내므로 그래야 추론의 말을
        # 들을 수 있다
        stat = labels.stats
        if stat is None:
            continue
        layout = frozenset(item.path for item in labels.tables
                           if item.kind in ("degenerate_row",
                                            "degenerate_col", "grid"))
        guess = {}
        for item in _headings.label(sites_of(doc), stat, declared=False,
                                    layout=layout):
            guess[item.path] = item.level
        for path, value in sorted(direct.items()):
            tally["문단 직접 선언"] += 1
            levels[value] += 1
            here = guess.get(path)
            declared = max(1, min(6, value + 1))
            if here is None:
                ways["추론은 **제목이 아니다** 라고 한다"] += 1
                tally["불일치"] += 1
                hit = True
            elif here != declared:
                ways["추론이 **다른 수준**이다 (선언 h%d · 추론 h%d)"
                     % (declared, here)] += 1
                tally["불일치"] += 1
                hit = True
            else:
                ways["일치"] += 1
                hit = False
            if hit and len(rows) < 60:
                text = got[path].para.text.strip()
                rows.append((name[:20], path, value, declared,
                             here if here else 0, len(text), text[:50]))
    print("## 규모")
    print("   문단 직접 선언 **%d개 · %d문서** · 불일치 **%d개 (%.1f%%)**"
          % (tally["문단 직접 선언"], len(docs), tally["불일치"],
             100.0 * tally["불일치"] / tally["문단 직접 선언"]
             if tally["문단 직접 선언"] else 0))
    print()
    print("## ① `outlineLvl` 값별 분포")
    print("   %-8s %8s %s" % ("val", "개", "뜻"))
    for value in sorted(levels):
        mean = ("**본문 수준 — 제목이 아니다**" if value == 9
                else "제목 h%d" % max(1, min(6, value + 1)))
        print("   %-8d %8d %s" % (value, levels[value], mean))
    print()
    print("## ② 어긋나는 방향")
    for key, n in ways.most_common():
        print("   %-48s %6d" % (key, n))
    print()
    print("## ③ 예시")
    print("   %-20s %-26s %4s %5s %5s %5s  %s"
          % ("문서", "경로", "val", "선언", "추론", "길이", "글자"))
    for one in rows[:14]:
        print("   %-20s %-26s %4d  h%-3d  h%-3d %5d  %r"
              % (one[0], one[1][:26], one[2], one[3], one[4], one[5],
                 one[6]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
