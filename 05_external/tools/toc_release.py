# -*- coding: utf-8 -*-
"""F8-3 보고 — 목차 구역의 **제목 해제**가 무엇을 바꾸는가. 측정 전용.

    PYTHONPATH=03_src python3 05_external/tools/toc_release.py <경로...>

F8-3 이 `headings.label(blocked=…)` 로 목차 구역의 문단을 제목에서 뺐다
(D-67). 그 규칙을 **켠 결과와 끈 결과**를 같은 실행에서 돌려 견준다 —
기댓값을 상수로 적지 않는다 (§6.5).

## 무엇을 내는가

    ① 해제된 문단 수            신호별(`toc_field` · `toc_style` · 둘 다)
    ② 구역 **밖** `toc N` 제목   글자 전부 (지시가 "11개" 라고 적은 집합)
    ③ 제목 경로가 바뀐 블록      상위 제목의 사슬이 달라진 블록 수와 문서 수

③ 이 생기는 까닭: `headings.label` 이 수준을 **문서 내 상대값**으로 준다
(`tier - base + 1`). 목차 항목이 그 문서에서 가장 작은 `tier` 를 들고
있었다면, 해제하면 `base` 가 올라가 **남은 제목의 수준이 함께 움직인다.**
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                       # noqa: E402
from word2md.dla import headings as _headings                   # noqa: E402
from word2md.dla import pipeline, walk                          # noqa: E402


def flat(text):
    return " ".join((text or "").split())


def chains(sites, heads):
    """블록마다 **상위 제목의 사슬**. `{경로: (글자, …)}`."""
    level = {item.path: item.level for item in heads}
    text = {item.path: flat(item.text) for item in heads}
    out, stack = {}, {}
    for site in sites:
        here = level.get(site.path)
        if here is not None:
            for key in [k for k in stack if k >= here]:
                del stack[key]
            stack[here] = text.get(site.path, "")
        out[site.path] = tuple(stack[k] for k in sorted(stack))
    return out


def main(argv) -> int:
    tally = collections.Counter()
    outside, moved, rows = [], collections.Counter(), []
    docs = set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
        except BaseException:                                   # noqa: BLE001
            continue
        if labels.stats is None:
            continue
        name = os.path.basename(src)
        sign = {item.path: item for item in labels.tocs}
        sites = pipeline._outside_box(walk.paragraphs(doc)
                                      + walk.parts(doc))
        layout = frozenset(item.path for item in labels.tables
                           if item.kind in pipeline._PROMOTE)
        off = _headings.label(sites, labels.stats, layout=layout,
                              blocked=())
        on = labels.headings
        gone = {item.path: item for item in off}
        kept = {item.path for item in on}
        for path, item in gone.items():
            if path in kept:
                continue
            tally["해제된 문단"] += 1
            docs.add(name)
            mark = sign.get(path)
            if mark is None:
                tally["라벨 없이 사라졌다 (설명되지 않는다)"] += 1
                continue
            if mark.field >= 0 and mark.style is not None:
                tally["둘 다 (`toc_field` ∧ `toc_style`)"] += 1
            elif mark.field >= 0:
                tally["`toc_field` 만"] += 1
            else:
                tally["`toc_style` 만 — 구역 **밖**"] += 1
                outside.append((name, path, flat(item.text)))
        # ③ 제목 경로
        before = chains(sites, off)
        after = chains(sites, on)
        hit = [p for p in before if before[p] != after.get(p, ())]
        if hit:
            moved[name] = len(hit)
            for path in hit[:2]:
                if len(rows) < 10:
                    rows.append((name, path, before[path][-3:],
                                 after.get(path, ())[-3:]))
    print("## ① 해제된 문단")
    print("   %-36s %8d" % ("해제된 문단", tally["해제된 문단"]))
    for key in ("둘 다 (`toc_field` ∧ `toc_style`)", "`toc_field` 만",
                "`toc_style` 만 — 구역 **밖**",
                "라벨 없이 사라졌다 (설명되지 않는다)"):
        print("   %-36s %8d" % (key, tally[key]))
    print("   문서 **%d개**" % len(docs))
    print()
    print("## ② 구역 **밖** `toc N` 제목 — 글자 전부 (%d개)" % len(outside))
    print("   %-26s %-22s %s" % ("문서", "경로", "글자"))
    for one in outside:
        print("   %-26s %-22s %r" % (one[0][:26], one[1][:22], one[2][:60]))
    print()
    print("## ③ 제목 경로가 바뀐 블록")
    print("   블록 **%d개** · 문서 **%d개**"
          % (sum(moved.values()), len(moved)))
    print("   %-40s %8s" % ("문서", "블록"))
    for name, n in moved.most_common():
        print("   %-40s %8d" % (name[:40], n))
    print()
    print("   예시 — 사슬의 끝 세 칸")
    for one in rows:
        print("   %-26s %-20s" % (one[0][:26], one[1][:20]))
        print("       전 %s" % list(one[2]))
        print("       후 %s" % list(one[3]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
