# -*- coding: utf-8 -*-
"""U-1 부수 발견 — `w:sdt` 로 감싼 본문 블록이 **출력에서 사라진다**. 측정 전용.

    python3 05_external/tools/sdt_lost.py <unwrap.json>

`unwrap_worker.py` 가 적은 `emitted` 가 거짓인 `본문` 길 문단을 모아, 그 글자가
**최종 Markdown 에 실제로 없는지** 문서를 다시 변환해 확인한다. `_paragraph`
를 지나지 않는 것과 글자를 잃는 것은 다른 사건이므로 둘을 가른다.

## 자리

    refined 라벨      있다 — container="body" · parent="body[0]sdt"
    tree.build        `by_parent["body"]` 만 거둔다 (`ir1/tree.py:299`)
                      → parent 가 `body[0]sdt` 인 노드가 트리에 안 들어온다
    emit.render       root.members 를 돌므로 그 노드를 못 본다

**비교 방법의 한계**: 앞 24자를 부분 문자열로 찾는다. 같은 글자가 문서 다른
자리에 있으면 "있다" 로 세진다 — 손실을 **낮게** 센다 (`20b336af` 의
`중앙대학교` 가 그 경우다).

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.
"""
from __future__ import annotations

import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

import word2md.__main__ as _cli                            # noqa: E402

SHAPE = re.compile(r"\[\d+\]")
NEST = re.compile(r"\.r\d+c\d+.*\.r\d+c\d+")


def main() -> int:
    with open(sys.argv[1], encoding="utf-8") as fp:
        rows = json.load(fp)
    hold, total = [], 0
    for row in rows:
        if "error" in row:
            continue
        lost = [p for p in row["paras"]
                if not p["emitted"] and not p["out"]
                and not NEST.search(p["path"])
                and p["lane"] not in ("표칸", "유지전폭")]
        total += len(lost)
        if lost:
            hold.append((row, lost))
    print("`_paragraph` 를 지나지 않은 문단 (중첩 표 칸·GFM 칸 제외) %d개 · "
          "%d문서" % (total, len(hold)))
    print()
    print("%-20s %6s %6s %7s  %s" % ("문서", "미발행", "손실", "글자", "길"))
    gone, chars, docs = 0, 0, set()
    shapes = collections.Counter()
    lanes = collections.Counter()
    for row, lost in hold:
        markdown, _ = _cli.convert(row["path"])
        miss = [p for p in lost if p["text"][:24] not in markdown]
        gone += len(miss)
        chars += sum(p["len"] for p in miss)
        if miss:
            docs.add(row["src"])
        for p in miss:
            shapes[SHAPE.sub("[n]", p["path"])] += 1
            lanes[p["lane"]] += 1
        print("%-20s %6d %6d %7d  %s"
              % (row["src"][:20], len(lost), len(miss),
                 sum(p["len"] for p in miss),
                 dict(collections.Counter(p["lane"] for p in miss))))
    print()
    print("합계 — 출력에 **없는** 문단 %d개 · %d자 · %d문서"
          % (gone, chars, len(docs)))
    print("길 분포 %s" % dict(lanes))
    print()
    print("경로 꼴")
    for key, n in shapes.most_common(8):
        print("   %-32s %d" % (key, n))
    print()
    print("최소 재현 — pandoc 픽스처 `nested_sdt.docx`")
    for row, lost in hold:
        if not row["src"].startswith("nested_sdt"):
            continue
        markdown, _ = _cli.convert(row["path"])
        for p in lost:
            print("   %-22s %-20r 출력에 %s"
                  % (p["path"], p["text"][:20],
                     "있다" if p["text"][:24] in markdown else "**없다**"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
