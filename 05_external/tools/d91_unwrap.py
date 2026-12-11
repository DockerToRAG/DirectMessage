# -*- coding: utf-8 -*-
"""D-91 — 표를 **어느 경로로** 푸는가. 그리고 `(가) 1×1` 로 풀리는 표가
**보이는 테두리를 가졌는가**.

**제품을 import 한다.** 묻는 것이 "제품이 지금 무엇을 하는가" 이므로
독립 구현이 아니라 제품 자신에게 물어야 한다 — `tables.classify` 와
`borders.analyze` 를 그대로 쓴다. 독립 구현으로 다시 짜면 **제품의 동작이
아니라 내 해석**을 재게 된다.

**이 도구는 한 방향만 센다** (AGENTS §6.6). 세는 것은 **판정**(풀린다 /
둔다 / 그 사유)이고 **출력에 나간 글자**가 아니다. 그러므로 이 도구로
"글자를 잃는다/잃지 않는다" 를 말할 수 없다 — 그 질문은 출력을 읽는
도구의 것이다.

왜 있는가. D-91 의 경로 `(가) 1×1` 은 **테두리를 보지 않는다** — 근거가
"묶을 열이 없으니 열 이름과 값의 결합을 잃을 수 없다" 이고 투명성이
아니다. 그 경로로 풀리는 표 가운데 **실제로 보이는 선을 가진 것이 몇인가**
가 D-91 에 적혀 있지 않았다 (사용자 지적 2026-12-11).

쓰는 법
    PYTHONPATH=03_src python3 05_external/tools/d91_unwrap.py <문서...>

**이름이 아니라 경로로 집계한다** — 같은 이름의 문서가 다섯 쌍 있다
(F-70).
"""

from __future__ import annotations

import collections
import sys

from word2md import parse
from word2md.dla import borders, tables, walk


def main(argv):
    route = collections.Counter()
    unwrapped_docs = collections.Counter()
    bordered = []
    broken = []

    for path in argv:
        try:
            doc = parse.parse(path)
            sheet = borders.sheet_of(doc)
            sites = walk.tables(doc)
            labels = tables.classify(sites, doc)
        except Exception as exc:                 # noqa: BLE001
            broken.append((path, type(exc).__name__))
            continue

        for site, lab in zip(sites, labels):
            verdict = "푼다" if lab.unwrap else "둔다"
            route[("사유", verdict, lab.unwrap_why)] += 1
            route[("종류", lab.kind, verdict)] += 1
            route[("합", verdict)] += 1
            if not lab.unwrap:
                continue
            unwrapped_docs[path] += 1
            if not lab.unwrap_why.startswith("(가)"):
                continue
            # **`(가)` 는 테두리를 보지 않는다** — 그래서 따로 묻는다
            got = borders.analyze(site.table, sheet)
            route[("1×1 보이는 선", "있다" if got.lines else "없다")] += 1
            if got.lines:
                bordered.append((path, site.path, got.lines))

    kept = route[("합", "둔다")]
    cut = route[("합", "푼다")]
    total = kept + cut

    print("# D-91 — 푸는 경로와 `(가)` 의 테두리")
    print()
    print("문서 %d · 읽지 못한 문서 %d · 표 %d · 푸는 문서 %d"
          % (len(argv), len(broken), total, len(unwrapped_docs)))
    print()
    print("| 판정 | 사유 | 표 |")
    print("|---|---|---:|")
    for key in sorted(k for k in route if k[0] == "사유"):
        print("| %s | %s | %d |" % (key[1], key[2], route[key]))
    print()
    print("| 종류 | 푼다 | 둔다 |")
    print("|---|---:|---:|")
    for kind in sorted({k[1] for k in route if k[0] == "종류"}):
        print("| %s | %d | %d |" % (kind, route[("종류", kind, "푼다")],
                                    route[("종류", kind, "둔다")]))
    print()
    print("푼다 %d / %d · 둔다 %d / %d" % (cut, total, kept, total))
    print()
    print("## `(가) 1×1` 로 풀리는 표의 테두리")
    print()
    has = route[("1×1 보이는 선", "있다")]
    none = route[("1×1 보이는 선", "없다")]
    print("보이는 선 있다 %d · 없다 %d · 합 %d" % (has, none, has + none))
    print("푸는 표 전체에서의 몫: %d / %d" % (has, cut))
    print()
    print("### 테두리를 가졌는데 풀리는 표 (전수)")
    print()
    for path, where, lines in sorted(bordered):
        print("   %-72s %-12s 선 %d구간" % (path, where, lines))
    if broken:
        print()
        print("### 읽지 못한 문서")
        for path, why in broken:
            print("   %s  (%s)" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
