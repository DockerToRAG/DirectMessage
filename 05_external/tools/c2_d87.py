# -*- coding: utf-8 -*-
"""C2 · D-87 판정표 — **추론이 막힌 32블록**을 사람이 판정한다.

D-87 로 실효 `outlineLvl 9` 인 블록이 추론 후보에서도 빠졌다. 그 32개가
**정말 제목이 아닌가**는 사람만 안다. 사용자 지시로 E-3 정답 표본의
"판정 필요" 대상에 넣는다 (2026-12-04).

## 왜 기존 판정표에 못 끼우는가

그 32개가 든 **6문서가 표본에 하나도 없다** (`H0_gold/` 전수 확인). 그리고
문서가 크다 — `85cb35fd` 는 제목이 **1,256개**다. 흐름 블록을 다 담으면
사람이 볼 수 없다.

그래서 **32개와 그 앞뒤 제목만** 담는다. 판정자가 상대 수준을 매길 수
있게 **주변 제목의 지금 수준**을 함께 적는다 — 전역 계층을 다 보여 주는
대신 그 자리의 이웃을 보여 주는 것이고, E-DFS 의 쌍 비교와 같은 결이다.

## 판정할 것 둘 (계획 §4 E-3)

    제목인가              `0` 본문 · `1~n` 상대 수준 · `?` 판정 불가
    문서 안의 상대 수준     주변 제목의 수준을 보고 적는다

    python3 -I 05_external/tools/c2_d87.py <문서...> [--out <디렉터리>]
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                   # noqa: E402
from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import h1_decl as H1                                        # noqa: E402

OUT = os.path.join(ROOT, "05_external", "results", "D87_gold")
# 앞뒤로 보여 줄 제목 수. 판정자가 상대 수준을 매길 만큼만
NEIGHBOURS = 2
NOT_A_HEADING = 9


def blocked(site):
    """실효 `outlineLvl 9` 로 추론이 막힌 블록인가 — **도구가 다시 판정한다**.

    제품의 `headings.blocked_by_outline` 을 부르지 않는다. 그 함수를
    쓰면 제품이 규칙을 바꿀 때 판정표도 같이 움직여, 사람이 판정할
    대상이 조용히 달라진다 (AGENTS §6.5).
    """
    para = site.para
    if para.outline == NOT_A_HEADING:
        pass
    elif para.outline is None and para.style.outline == NOT_A_HEADING:
        pass
    else:
        return False
    key = getattr(para.style, "key", "")
    return not (key.startswith("heading") and key[7:].isdigit()
                or key == "title")


def rows_of(path):
    """`(판정 대상 줄, 전체 흐름 블록 수)`."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    heads = {one.path: one for one in labels.headings}
    sites = _walk.paragraphs(doc)
    flow = [one for one in sites if not one.in_table]
    stat = None
    targets = [i for i, one in enumerate(flow) if blocked(one)]
    if not targets:
        return [], len(flow)

    # 보여 줄 자리 — 대상과 그 앞뒤 제목 몇 개
    show = set(targets)
    for at in targets:
        for step in (-1, 1):
            found = 0
            cursor = at + step
            while 0 <= cursor < len(flow) and found < NEIGHBOURS:
                if flow[cursor].path in heads:
                    show.add(cursor)
                    found += 1
                cursor += step
    del stat

    out = []
    for index in sorted(show):
        site = flow[index]
        got = heads.get(site.path)
        decl = _headings.declared_tier(site)
        para = site.para
        raw = (para.outline if para.outline is not None
               else getattr(para.style, "outline", None))
        out.append(dict(
            path=site.path,
            text=site.text.strip().replace("\t", " ")[:52],
            target=index in targets,
            now=got.level if got is not None else 0,
            source=got.source if got is not None else "-",
            evidence=decl[1] if decl else "-",
            outline=raw if raw is not None else "",
            style=getattr(para.style, "ident", "")
            or getattr(para.style, "key", ""),
            sigma=H1.signature(para, None, None, None)
            if False else "",
        ))
    return out, len(flow)


def write(path, rows, total, where):
    name = os.path.basename(path)
    stem = name[:-5] if name.endswith(".docx") else name
    out = os.path.join(where, "D87__%s.tsv" % stem[:40])
    head = ("블록ID", "글자앞부분", "대상", "지금판정", "출처",
            "선언출처", "outlineLvl", "스타일", "정답수준", "판정필요")
    with open(out, "w", encoding="utf-8", newline="\n") as box:
        box.write("# %s\n" % path)
        box.write("# 흐름 블록 %d · 보여 주는 줄 %d · **판정 대상 %d**\n"
                  % (total, len(rows),
                     sum(1 for one in rows if one["target"])))
        box.write("# 정답수준 — 0 본문 · 1~n 상대 수준 · ? 판정 불가\n")
        box.write("# `대상` 이 `O` 인 줄이 D-87 로 평문이 된 블록이다.\n")
        box.write("# 나머지 줄은 **주변 제목**이고 지금 수준을 보여 준다 —\n")
        box.write("# 상대 수준을 매길 자리로만 쓴다 (정답 칸은 비워 둔다).\n")
        box.write("\t".join(head) + "\n")
        for one in rows:
            box.write("\t".join((
                one["path"], one["text"],
                "O" if one["target"] else "",
                str(one["now"]) if one["now"] else "평문",
                one["source"], one["evidence"],
                str(one["outline"]), one["style"][:24],
                "", "판정 필요" if one["target"] else "참고")) + "\n")
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    ap.add_argument("--out", default=OUT)
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)

    made = []
    bad = []
    for path in sorted(args.docs):
        try:
            rows, total = rows_of(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        if not rows:
            continue
        where = write(path, rows, total, args.out)
        made.append((os.path.basename(path), H1.group_of(path), total,
                     len(rows), sum(1 for one in rows if one["target"]),
                     os.path.basename(where)))

    print("# C2 · D-87 판정표")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("%-34s %-6s %8s %8s %10s" % ("문서", "집단", "흐름 블록",
                                       "보여 줄 줄", "판정 대상"))
    for name, band, total, shown, target, _file in made:
        print("%-34s %-6s %8d %8d %10d"
              % (name[:34], band, total, shown, target))
    print()
    print("%-34s %-6s %8s %8d %10d"
          % ("합계", "", "", sum(one[3] for one in made),
             sum(one[4] for one in made)))
    print()
    print("판정표 — `%s/`" % os.path.relpath(args.out, ROOT))
    for _n, _b, _t, _s, _g, f in made:
        print("   %s" % f)
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
