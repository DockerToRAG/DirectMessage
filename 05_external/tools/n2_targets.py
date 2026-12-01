# -*- coding: utf-8 -*-
"""N-2 · 정답 대조의 **대상 목록**을 만든다.

정답은 사용자가 Word 에서 "일반 텍스트(.txt)" 로 저장한 파일이다. 사람이
해야 하는 일이므로, **무엇을 왜 열어야 하는지**가 목록에 적혀 있어야 한다.

문서마다 **어떤 꼴을 시험하는지**를 세어 붙인다 — 다단 꼴 · `)` 나 괄호
꼴 · `ganada`·`decimalEnclosedCircle` 같은 꼴 · `startOverride` ·
`isLgl` · 스타일 사슬. 층을 나눌 때 쓰는 값도 이것이다.

층은 (다단 꼴이 있는가) × (제품이 못 보는 스타일 사슬이 있는가) 넷이고,
층마다 `--per` 문서를 씨앗 고정으로 뽑는다. 골든 4문서는 **늘 넣는다**.

    python3 05_external/tools/n2_targets.py <문서...> [--per 3] [--seed 0]
"""

from __future__ import annotations

import argparse
import collections
import os
import random
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import h1_decl as H1                                        # noqa: E402
import n1_census as N1                                      # noqa: E402

_PLACE = re.compile(r"%\d")
# 괄호나 `)` 가 든 꼴. **낱말 목록이 아니라 둘레 글자**로 가른다
_BRACKET = re.compile(r"[()\[\]]")
# 라틴·숫자가 아닌 번호 꼴
_LOCAL_FMT = ("ganada", "chosung", "decimalEnclosedCircle",
              "koreanCounting", "koreanDigital", "ideographDigital")


def profile(path):
    """문서 하나가 **무엇을 시험하는가**."""
    styles = N1.styles_of(path)
    lvl, shapes, fmts, pstyle_head, abstract_of = N1.numbering_of(path, styles)
    bracket = sum(count for shape, count in shapes.items()
                  if _BRACKET.search(shape) and "%" in shape)
    local = sum(fmts.get(name, 0) for name in _LOCAL_FMT)
    return dict(
        path=path, group=H1.group_of(path),
        multi=lvl.get("다단 꼴", 0), bracket=bracket, local=local,
        start=lvl.get("startOverride", 0), lgl=lvl.get("isLgl", 0),
        restart=lvl.get("lvlRestart", 0),
        link=lvl.get("numStyleLink", 0) + lvl.get("styleLink", 0),
        shared=sum(1 for v in collections.Counter(
            abstract_of.values()).values() if v >= 2))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="n2_targets")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--per", type=int, default=3)
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    rows, broke = [], []
    for path in args.paths:
        try:
            got = profile(path)
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
            continue
        rows.append(got)

    # 번호가 하나도 없는 문서는 대상이 아니다
    live = [g for g in rows
            if g["multi"] or g["bracket"] or g["local"] or g["start"]
            or g["lgl"] or g["link"]]
    gold = [g for g in rows if g["group"] == "골든"]

    strata = collections.defaultdict(list)
    for got in live:
        if got["group"] == "골든":
            continue
        strata[(bool(got["multi"]), bool(got["link"]))].append(got)

    # 사내 테스트 케이스를 쓸 수 없어 **사용자가 준 공개 문서**가 그
    # 자리를 대신한다 (2026-12-01). 골든과 같이 **늘 넣는다**
    stand_in = [g for g in live if "/au_gov/" in g["path"]]
    pick = list(gold) + sorted(stand_in, key=lambda g: g["path"])
    chosen = {g["path"] for g in pick}
    for key in sorted(strata):
        pool = sorted(strata[key], key=lambda g: g["path"])
        pool = [g for g in pool if g["path"] not in chosen]
        take = (pool if len(pool) <= args.per
                else random.Random(args.seed).sample(pool, args.per))
        pick.extend(take)
        chosen |= {g["path"] for g in take}

    print("# N-2 · 정답 대조의 대상 목록")
    print()
    print("정답은 **Word 에서 \"일반 텍스트(.txt)\" 로 저장한 파일**이다.")
    print("자동 번호가 그때 글자로 바뀐다. 아래 문서를 Word 로 열고,")
    print("`파일 → 다른 이름으로 저장 → 형식: 일반 텍스트` 로 저장해 주면 된다.")
    print("인코딩은 **UTF-8** 로 고른다.")
    print()
    print("문서 %d개 가운데 번호 선언이 있는 **%d개**에서 뽑았다. "
          "골든 4문서는 늘 넣는다." % (len(rows), len(live)))
    print("층은 (다단 꼴) × (스타일 사슬 링크) 넷이고 층마다 %d문서, "
          "씨앗 %d." % (args.per, args.seed))
    print()
    print("| 문서 | 집단 | 다단 | 괄호꼴 | 지역꼴 | startOver | isLgl "
          "| 링크 | 공유 |")
    print("|---|---|---:|---:|---:|---:|---:|---:|---:|")
    for got in pick:
        print("| `%s` | %s | %d | %d | %d | %d | %d | %d | %d |"
              % (got["path"], got["group"], got["multi"], got["bracket"],
                 got["local"], got["start"], got["lgl"], got["link"],
                 got["shared"]))
    print()
    # **최소 집합** — 여섯 꼴을 전부 덮는 가장 작은 조합 (탐욕법).
    # Word 로 여는 일은 사람이 하므로 작업량을 줄일 자리를 보여 준다
    FEATS = ("multi", "bracket", "local", "start", "lgl", "link")
    need = {f for f in FEATS if any(g[f] for g in pick)}
    cover, got = [], set()
    while need - got:
        best = max(pick, key=lambda g: (
            len({f for f in need if g[f]} - got), -len(g["path"])))
        gain = {f for f in need if best[f]} - got
        if not gain:
            break
        cover.append(best)
        got |= gain
    print("## 최소 집합 — 이것만 열어도 여섯 꼴을 전부 덮는다")
    print()
    for got_one in cover:
        marks = " · ".join(f for f in FEATS if got_one[f])
        print("   `%s`" % got_one["path"])
        print("      덮는 꼴 — %s" % marks)
    print()
    print("덮지 못한 꼴 — %s" % (", ".join(sorted(need - got)) or "없다"))
    print()
    print("열 뜻 — **다단**: `%1.%2.` 처럼 앞 수준을 참조하는 `w:lvl` 수 · "
          "**괄호꼴**: `(%1)`·`%1)` ·")
    print("**지역꼴**: `ganada`·`decimalEnclosedCircle` 등 · "
          "**startOver**: 시작 번호 재지정 ·")
    print("**링크**: `numStyleLink`·`styleLink` · **공유**: 같은 "
          "`abstractNumId` 를 둘 이상이 가리킴")
    print()
    for path, why in broke:
        print("실패 `%s` — %s" % (path, why))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
