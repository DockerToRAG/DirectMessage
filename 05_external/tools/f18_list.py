# -*- coding: utf-8 -*-
"""F-18 — 문단 직접 선언 184개의 **전수 목록**. 측정 전용.

    python3 05_external/tools/f18_list.py <경로...>

`f18_split.py` 는 **집계**를 낸다 (분포 · 방향 · 예시 14개). 이 도구는
**목록**을 낸다 — 사용자 결정(2026-11-27) 이 F-18 (b) 의 근거로 "추론은
제목이 아니다 라고 하는 108개" 의 전수를 결정 기록에 남기라고 했기 때문이다.

같은 자리를 쓴다 — 사이트는 `pipeline._outside_box` 를 그대로 부르고,
추론은 `headings.label(declared=False)` 로 **추론 경로만** 돌린다.

**지금 무엇이 나가는가도 함께 낸다** (§⑤) — `labels.headings` 를 **그대로**
읽는다. "지금대로 둔다" 가 무엇인지는 말이 아니라 이 값이 말한다.

**(c) 는 하지 않는다.** 수준이 다른 49개를 추론의 근거별(번호에서 온 수준 /
번호 없음 일괄 h1 / 그 밖)로 가르는 것은 뒤로 미룬 측정이다. 여기서는
49개도 **목록으로만** 낸다.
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
from word2md.dla import pipeline, walk                      # noqa: E402


def sites_of(doc):
    return pipeline._outside_box(walk.paragraphs(doc) + walk.parts(doc))


def one(src):
    """`[(문서, 경로, val, 선언, 추론, 지금, 글자)]` — 한 문서.

    `선언` 은 `val + 1` 을 **Emit 의 잘림**(`max(1, min(6, …))`)까지 먹인
    값이다. `지금` 은 실제 파이프라인(`labels.headings`)이 낸 수준이다.
    """
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    stat = labels.stats
    if stat is None:
        return []
    got = {s.path: s for s in walk.paragraphs(doc) + walk.parts(doc)}
    direct = {path: site.para.outline for path, site in got.items()
              if site.para.outline is not None}
    if not direct:
        return []
    layout = frozenset(item.path for item in labels.tables
                       if item.kind in ("degenerate_row", "degenerate_col",
                                        "grid"))
    guess = {item.path: item.level
             for item in _headings.label(sites_of(doc), stat, declared=False,
                                         layout=layout)}
    real = {item.path: item.level for item in labels.headings}
    name = os.path.basename(src)
    out = []
    for path, value in sorted(direct.items()):
        out.append((name, path, value, max(1, min(6, value + 1)),
                    guess.get(path), real.get(path),
                    got[path].para.text.strip()))
    return out


def mark(level):
    return ("h%d" % level) if level else "—"


def table(rows, head):
    print("   %-22s %-24s %4s %5s %5s %5s %5s  %s" % head)
    for name, path, value, said, here, now, text in rows:
        print("   %-22s %-24s %4d  h%-3d  %-4s  %-4s %5d  %r"
              % (name[:22], path[:24], value, said, mark(here), mark(now),
                 len(text), text[:52]))


def main(argv) -> int:
    rows = []
    for src in argv:
        try:
            rows.extend(one(src))
        except BaseException:                               # noqa: BLE001
            continue
    none = [r for r in rows if r[4] is None]
    diff = [r for r in rows if r[4] is not None and r[4] != r[3]]
    same = [r for r in rows if r[4] is not None and r[4] == r[3]]
    docs = {r[0] for r in rows}
    print("## 규모")
    print("   선언 **%d개 · %d문서** — 추론이 제목 아님 **%d** · 수준 다름 "
          "**%d** · 일치 **%d**"
          % (len(rows), len(docs), len(none), len(diff), len(same)))
    print()
    print("## ① 추론은 **제목이 아니다** 라고 한다 — %d개 (문서별)"
          % len(none))
    by = collections.Counter(r[0] for r in none)
    vals = collections.defaultdict(collections.Counter)
    for row in none:
        vals[row[0]][row[2]] += 1
    print("   %-22s %6s  %s" % ("문서", "개", "val 분포"))
    for name, n in sorted(by.items(), key=lambda kv: (-kv[1], kv[0])):
        print("   %-22s %6d  %s"
              % (name[:22], n,
                 " · ".join("%d:%d" % (v, c)
                            for v, c in sorted(vals[name].items()))))
    print()
    print("## ② 추론은 제목이 아니다 — 전수 %d개" % len(none))
    table(none, ("문서", "경로", "val", "선언", "추론", "지금", "길이",
                 "글자"))
    print()
    print("## ③ 수준이 다르다 — 전수 %d개 (근거별 가르기는 뒤 측정)"
          % len(diff))
    table(diff, ("문서", "경로", "val", "선언", "추론", "지금", "길이",
                 "글자"))
    print()
    print("## ④ 일치 — %d개 (문서별)" % len(same))
    for name, n in sorted(collections.Counter(r[0] for r in same).items(),
                          key=lambda kv: (-kv[1], kv[0])):
        print("   %-22s %6d" % (name[:22], n))
    print()
    print("## ⑤ **지금** 무엇이 나가는가 — `labels.headings` 를 그대로 읽는다")
    print("   %-28s %8s %8s %8s" % ("갈래", "제목이 된다", "안 된다", "계"))
    for key, part in (("추론은 제목이 아니다", none),
                      ("수준이 다르다", diff), ("일치", same)):
        got = sum(1 for r in part if r[5] is not None)
        print("   %-28s %8d %8d %8d" % (key, got, len(part) - got, len(part)))
    print()
    print("   `지금` 의 수준 분포 (선언 갈래 전체) — **h7 이상은 Emit 이 "
          "h6 으로 조용히 자른다**")
    spread = collections.Counter(r[5] for r in rows)
    for key in sorted(spread, key=lambda k: (k is None, k)):
        print("   %-28s %8d%s"
              % (mark(key), spread[key],
                 "   ← 잘린다" if key and key > 6 else ""))
    print()
    print("## ⑥ 갈래를 **지금 수준**으로 다시 센다")
    print("   §①~④ 의 `선언` 칸은 `max(1, min(6, val + 1))` 이다. 제품은")
    print("   그렇게 매기지 않는다 — `label()` 이 문서 내 **상대 수준**을")
    print("   준다. 그래서 `수준 다름` 의 수는 기준에 따라 달라진다.")
    print("   (`제목 아님` 은 추론 쪽만 보므로 기준과 무관하다)")
    print()
    alt_diff = [r for r in rows if r[4] is not None and r[4] != r[5]]
    alt_same = [r for r in rows if r[4] is not None and r[4] == r[5]]
    print("   %-28s %10s %10s" % ("갈래", "val+1 기준", "지금 기준"))
    print("   %-28s %10d %10d" % ("추론은 제목이 아니다", len(none),
                                  len(none)))
    print("   %-28s %10d %10d" % ("수준이 다르다", len(diff), len(alt_diff)))
    print("   %-28s %10d %10d" % ("일치", len(same), len(alt_same)))
    print()
    print("   두 기준이 **다르게 재는** 선언 %d개"
          % sum(1 for r in rows if r[4] is not None
                and (r[4] != r[3]) != (r[4] != r[5])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
