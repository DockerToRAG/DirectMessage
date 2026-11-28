# -*- coding: utf-8 -*-
"""F8-2 보고 — 목차 라벨의 분포와 **두 집합의 현재 판정**. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/toc_label.py <경로...>

F8-2 가 `D1` 에 목차 라벨을 넣었다 (`dla/tocs.py`). 그 라벨이

    ① TOC-1 §3 의 교차표와 같은가
    ② 필드 구역 안이지만 `toc N` 이 **아닌** 문단과 `docPartGallery` 만
       있는 문단은 **지금 무엇으로 판정되는가** (제목 / 본문 / 그 밖)
    ③ `toc N` 을 `basedOn` 으로 **물려받은** 스타일을 쓰는 문단은 몇인가

를 낸다. 판정은 `labels.refined` 의 **태그를 그대로** 읽는다 — 제품의
판정을 베끼지 않고 읽는다.

## 분모 주의

TOC-1 은 결과 구역에서 **글자를 낸** 문단만 셌고, 라벨은 필드가 **걸친**
문단을 모두 담는다 (D-65). 차이는 글자 없는 문단 **18개**다. 교차표를
견줄 때 그 18개가 `필드 O` 쪽에 더 있어야 **맞는** 것이다.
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
from word2md.dla import pipeline, walk                          # noqa: E402

TOC_STYLE = re.compile(r"^toc(\d+)$")


def flat(text):
    return " ".join((text or "").split())


def main(argv) -> int:
    grid = collections.Counter()
    judge = collections.defaultdict(collections.Counter)
    rows = collections.defaultdict(list)
    tally = collections.Counter()
    docs = set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                                   # noqa: BLE001
            continue
        name = os.path.basename(src)
        sites = {s.path: s for s in walk.paragraphs(doc) + walk.parts(doc)}
        tag = {node.path: node.tag for node in labels.refined}
        if labels.tocs:
            docs.add(name)
        for item in labels.tocs:
            key = (item.field >= 0, item.gallery, item.style is not None)
            grid[key] += 1
            where = tag.get(item.path, "(태그 없음)")
            site = sites.get(item.path)
            text = flat(site.text) if site is not None else ""
            if key == (True, False, False) or key == (True, True, False):
                judge["필드 구역 안 · `toc N` 아님"][where] += 1
                if len(rows["필드"]) < 5:
                    rows["필드"].append((name, item.path, where, text[:48]))
            if key == (False, True, False):
                judge["`docPartGallery` 만"][where] += 1
                if len(rows["gallery"]) < 5:
                    rows["gallery"].append((name, item.path, where,
                                            text[:48]))
            if item.style is not None:
                judge["`toc N` 스타일"][where] += 1
        # ③ 물려받은 이름
        for site in walk.paragraphs(doc):
            own = TOC_STYLE.match(site.para.style.own_key)
            full = TOC_STYLE.match(site.para.style.key)
            if own is not None:
                tally["자신의 `w:name` 이 `toc N`"] += 1
            elif full is not None:
                tally["`basedOn` 으로 물려받음"] += 1
                if len(rows["물려받음"]) < 5:
                    rows["물려받음"].append((name, site.path,
                                             site.para.style.ident,
                                             flat(site.text)[:40]))
    print("## ① 라벨 분포 — 세 신호의 교차표 (문단 단위)")
    print("   %-8s %-8s %-8s %8s" % ("필드", "gallery", "toc N", "문단"))
    for key in sorted(grid, key=lambda k: (-grid[k], k)):
        print("   %-8s %-8s %-8s %8d"
              % ("O" if key[0] else "·", "O" if key[1] else "·",
                 "O" if key[2] else "·", grid[key]))
    print("   라벨이 붙은 문단 **%d개** · 문서 **%d개**"
          % (sum(grid.values()), len(docs)))
    print()
    print("## ② 두 집합의 **현재 판정** (`labels.refined` 의 태그)")
    for key in ("필드 구역 안 · `toc N` 아님", "`docPartGallery` 만",
                "`toc N` 스타일"):
        line = judge[key]
        print("   %-28s %s"
              % (key, " · ".join("%s %d" % (k, n)
                                 for k, n in line.most_common())
                 or "(없다)"))
    print()
    for key, label in (("필드", "필드 구역 안 · `toc N` 아님"),
                       ("gallery", "`docPartGallery` 만")):
        print("   예시 — %s" % label)
        print("   %-26s %-22s %-10s %s" % ("문서", "경로", "태그", "글자"))
        for one in rows[key]:
            print("   %-26s %-22s %-10s %r"
                  % (one[0][:26], one[1][:22], one[2], one[3]))
        if not rows[key]:
            print("   (없다)")
        print()
    print("## ③ `toc N` 이름의 출처")
    for key in ("자신의 `w:name` 이 `toc N`", "`basedOn` 으로 물려받음"):
        print("   %-30s %8d" % (key, tally[key]))
    for one in rows["물려받음"]:
        print("   %-26s %-22s %-14s %r"
              % (one[0][:26], one[1][:22], one[2][:14], one[3]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
