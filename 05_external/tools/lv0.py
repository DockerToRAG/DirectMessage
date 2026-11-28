# -*- coding: utf-8 -*-
"""LV-0 — 제목 **수준의 범위**. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/lv0.py <경로...>

## 읽는 자리

    L_ours · 근거        IR₁ 라벨 (`labels.headings` 의 `level`·`source`·
                         `evidence`). **제품이 기록한 것을 그대로 읽는다**
    직접 `outlineLvl`     IR₀ `Paragraph.outline`
    스타일 사슬의 값       IR₀ `StyleRef.outline` (`styles.py` 가 `basedOn`
                         사슬을 이미 풀어 둔다)
    스타일 `w:name`       IR₀ `StyleRef.name`
    출력 형태            `emit` 의 자름을 **베끼지 않고** 출력에서 센다 —
                         변환한 Markdown 에서 그 글자로 시작하는 `#` 줄을
                         찾는다

## F-18 의 방향

    D1  직접 지정은 제목, 추론은 본문
    D2  직접 지정은 본문(값 9), 추론은 제목
    D3  둘 다 제목이지만 수준이 다름

추론은 `headings.label(declared=False)` 로 **따로** 돌린다 — 선언이 먼저
끝내므로 그래야 추론의 말을 들을 수 있다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                       # noqa: E402
from word2md.__main__ import convert                            # noqa: E402
from word2md.dla import headings as _headings                   # noqa: E402
from word2md.dla import pipeline, walk                          # noqa: E402

HASH = re.compile(r"^(#{1,6})\s+(.*)$")


def flat(text):
    return " ".join((text or "").split())


def emitted(text):
    """출력의 `(글자 → # 개수)`. **같은 글자가 여럿이면 첫 줄을 쓴다.**"""
    out = {}
    for line in text.split("\n"):
        found = HASH.match(line)
        if found:
            out.setdefault(flat(found.group(2)), len(found.group(1)))
    return out


def main(argv) -> int:
    spread = collections.Counter()
    docs = collections.defaultdict(set)
    deep, mid = [], collections.Counter()
    mid_docs = set()
    kinds = collections.Counter()
    ways = collections.Counter()
    rows = collections.defaultdict(list)
    used = collections.Counter()
    squeeze = 0
    over = set()
    for src in argv:
        name = os.path.basename(src)
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                                   # noqa: BLE001
            continue
        if labels.stats is None:
            continue
        heads = labels.headings
        sites = {s.path: s for s in walk.paragraphs(doc) + walk.parts(doc)}
        shown = None
        for item in heads:
            key = item.level if item.level < 10 else 10
            spread[key] += 1
            docs[key].add(name)
            if 7 <= item.level <= 9 or item.level >= 10:
                if shown is None:
                    shown = emitted(convert(src)[0])
            if 7 <= item.level <= 9:
                # **위를 막는다.** 첫 판은 `>= 7` 만 보고 수준 10 을 이
                # 칸에 넣어 "7~9 가 79블록" 이라고 냈다 (실제 26블록)
                mid[(item.level, shown.get(flat(item.text), 0))] += 1
                mid_docs.add(name)
            if item.level >= 10:
                site = sites.get(item.path)
                para = site.para if site is not None else None
                deep.append((name, item.path, flat(item.text)[:34],
                             item.source, item.evidence,
                             para.outline if para is not None else None,
                             para.style.outline if para is not None else None,
                             para.style.name if para is not None else "",
                             shown.get(flat(item.text), 0)))
        # ④ 문서마다 쓰인 서로 다른 수준의 수
        levels = sorted({item.level for item in heads})
        if levels:
            used[len(levels)] += 1
            if len(levels) > 6:
                over.add(name)
            # 상대 순위로 압축하면 몇이 7 이상으로 남는가
            rank = {value: index + 1 for index, value in enumerate(levels)}
            squeeze += sum(1 for item in heads if rank[item.level] >= 7)
        # ⑤ F-18 — 직접 선언과 추론
        direct = {path: site.para.outline for path, site in sites.items()
                  if site.para.outline is not None}
        if not direct:
            continue
        layout = frozenset(item.path for item in labels.tables
                           if item.kind in pipeline._PROMOTE)
        box = pipeline._outside_box(walk.paragraphs(doc) + walk.parts(doc))
        guess = {item.path: item for item in
                 _headings.label(box, labels.stats, declared=False,
                                 layout=layout)}
        mine = {item.path: item for item in heads}
        for path, value in sorted(direct.items()):
            said = guess.get(path)
            here = mine.get(path)
            if value == 9 and said is not None:
                way = "D2 — 직접은 본문(값 9) · 추론은 제목"
            elif said is None:
                way = "D1 — 직접은 제목 · 추론은 본문"
            elif here is not None and said.level != here.level:
                way = "D3 — 둘 다 제목 · 수준이 다르다"
            else:
                way = "일치"
            ways[way] += 1
            if way != "일치":
                kinds[(way, said.evidence if said is not None else "(없음)")] += 1
            if way != "일치" and len(rows[way]) < 3:
                site = sites[path]
                rows[way].append((name, path, value,
                                  site.para.style.outline,
                                  said.level if said is not None else None,
                                  said.evidence if said is not None else "-",
                                  flat(site.text)[:34]))
    print("## ① `L_ours` 분포")
    print("   %-8s %10s %10s" % ("수준", "블록", "문서"))
    for key in sorted(spread):
        print("   %-8s %10d %10d"
              % ("10 이상" if key == 10 else key, spread[key],
                 len(docs[key])))
    print()
    print("## ② `L_ours` ≥ 10 인 블록 전부 (%d개)" % len(deep))
    print("   %-22s %-16s %-34s %-9s %-5s %-5s %-16s %s"
          % ("문서", "경로", "글자", "근거", "직접", "스타일", "w:name",
             "출력 `#`"))
    for one in deep:
        print("   %-22s %-16s %-34s %-9s %-5s %-5s %-16s %d"
              % (one[0][:22], one[1][:16], one[2], one[3][:9],
                 one[5] if one[5] is not None else "-",
                 one[6] if one[6] is not None else "-",
                 (one[7] or "-")[:16], one[8]))
    print("   근거(evidence) 전문")
    for one in deep:
        print("   %-22s %-16s %s" % (one[0][:22], one[1][:16], one[4]))
    print()
    print("## ③ `L_ours` 가 7~9 인 블록 — 출력 형태까지")
    print("   블록 **%d개** · 문서 **%d개**"
          % (sum(mid.values()), len(mid_docs)))
    print("   %-8s %-12s %8s" % ("수준", "출력 `#` 개수", "블록"))
    for key in sorted(mid):
        print("   %-8d %-12s %8d"
              % (key[0], ("#" * key[1]) if key[1] else "(제목 줄 없음)",
                 mid[key]))
    print()
    print("## ④ 문서마다 쓰인 서로 다른 제목 수준의 수")
    print("   %-8s %8s" % ("가지 수", "문서"))
    for key in sorted(used):
        print("   %-8d %8d" % (key, used[key]))
    print("   6 을 넘는 문서 **%d개** · 상대 순위로 압축해도 7 이상으로 남는 "
          "블록 **%d개**" % (len(over), squeeze))
    print()
    print("## ⑤ F-18 — 불일치의 방향")
    for key, n in ways.most_common():
        print("   %-34s %8d" % (key, n))
    print()
    print("   추론 근거별 (불일치만)")
    for key, n in kinds.most_common(12):
        print("   %-34s %-28s %6d" % (key[0][:34], key[1][:28], n))
    print()
    for way in sorted(rows):
        print("   예시 — %s" % way)
        print("   %-22s %-18s %5s %7s %7s %-22s %s"
              % ("문서", "경로", "직접", "스타일", "추론", "추론 근거",
                 "글자"))
        for one in rows[way]:
            print("   %-22s %-18s %5d %7s %7s %-22s %r"
                  % (one[0][:22], one[1][:18], one[2],
                     one[3] if one[3] is not None else "-",
                     one[4] if one[4] is not None else "-",
                     (one[5] or "-")[:22], one[6]))
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
