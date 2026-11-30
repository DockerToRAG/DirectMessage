# -*- coding: utf-8 -*-
"""정답 표본 — **판정표만** 만든다. 에이전트는 정답 칸을 채우지 않는다.

층은 **H-1 의 문서 분류 넷**(선언없음 · 일관 · 정보추가 · 충돌) 과
**집단 둘**(우리 · 외부)의 곱이다. 층마다 무작위로 뽑고 씨앗을 고정한다.
증인 문서(`textbox_sample`)와 골든 4문서는 뺀다 — 골든은 이미 정답지가
있다.

분류는 **σ3** 기준이다. σ2 로 가르면 다른 층이 나오므로 어느 쪽인지
파일에 적는다.

판정표는 문서의 **흐름 블록 전부**에 한 줄씩이다. 제목만 적으면 "본문인데
제목으로 올라간 것" 을 사람이 표시할 자리가 없다.

열 일곱 — 블록ID · 글자앞부분 · 현행수준 · d(b)와출처 · σ2 · σ3 · 정답수준.
**정답수준은 비워 둔다.** 0 은 본문, 1~n 은 문서 안의 상대 수준, `?` 는
판정 불가다.

    python3 05_external/tools/h0_sample.py <문서...> --out <디렉터리>
"""

from __future__ import annotations

import argparse
import collections
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                  # noqa: E402
from word2md.dla import headings as _headings              # noqa: E402
from word2md.dla import pipeline as _pipeline              # noqa: E402
from word2md.dla import walk as _walk                      # noqa: E402

import h1_decl as H1                                       # noqa: E402

KINDS = ("선언없음", "일관", "정보추가", "충돌")
GROUPS = ("우리", "외부")


def rows_of(path):
    """문서 하나의 판정표 줄. 흐름 블록 전부."""
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    stat = labels.stats
    sites = [s for s in _walk.paragraphs(doc)
             if s.container == "body"
             and getattr(s.para, "origin", "") != "textbox"]
    level = {item.path: item.level for item in labels.headings}
    miss = collections.Counter()
    out = []
    for site in sites:
        sig = H1.signature(site.para, stat, doc.default_size, miss)
        got = _headings.declared_tier(site)
        decl = "%d / %s" % (got[0], got[1]) if got else "—"
        out.append((site.path,
                    site.text.strip().replace("\t", " ")[:60],
                    str(level.get(site.path, 0)),
                    decl,
                    H1._sig(H1.shrink(sig)),
                    H1._sig(sig),
                    ""))
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="h0_sample")
    ap.add_argument("paths", nargs="+")
    ap.add_argument("--out", default="05_external/results/H0_gold")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--per", type=int, default=5)
    args = ap.parse_args(argv)

    strata = collections.defaultdict(list)
    broke = []
    for path in args.paths:
        name = os.path.basename(path)
        if name == H1.WITNESS or name in H1.GOLDEN:
            continue
        try:
            got = H1.measure(path)
        except Exception as exc:                            # noqa: BLE001
            broke.append((path, "%s: %s" % (type(exc).__name__, exc)))
            continue
        if got["group"] not in GROUPS:
            continue
        strata[(got["group"], H1.classify(got, "s3"))].append(path)

    os.makedirs(args.out, exist_ok=True)
    index, total = [], 0
    for group in GROUPS:
        for kind in KINDS:
            pool = sorted(strata.get((group, kind), ()))
            pick = (pool if len(pool) <= args.per
                    else random.Random(args.seed).sample(pool, args.per))
            for path in pick:
                try:
                    rows = rows_of(path)
                except Exception as exc:                    # noqa: BLE001
                    broke.append((path, "%s: %s"
                                  % (type(exc).__name__, exc)))
                    continue
                stem = os.path.basename(path)[:-5][:40]
                where = os.path.join(args.out, "%s__%s__%s.tsv"
                                     % (group, kind, stem))
                with open(where, "w", encoding="utf-8",
                          newline="\n") as handle:
                    handle.write("# %s\n" % path)
                    handle.write("# 층 %s / %s (σ3 기준) · 줄 %d\n"
                                 % (group, kind, len(rows)))
                    handle.write("# 정답수준 — 0 본문 · 1~n 상대 수준 · "
                                 "? 판정 불가\n")
                    handle.write("블록ID\t글자앞부분\t현행수준\t"
                                 "d(b)와출처\tσ2\tσ3\t정답수준\n")
                    for row in rows:
                        handle.write("\t".join(row) + "\n")
                index.append((group, kind, len(pool), len(rows),
                              os.path.basename(where), path))
                total += len(rows)

    where = os.path.join(args.out, "INDEX.md")
    with open(where, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("# 정답 표본 — 판정표\n\n")
        handle.write("층 = H-1 문서 분류 넷(**σ3** 기준) × 집단 둘. "
                     "층마다 %d문서, 씨앗 %d.\n" % (args.per, args.seed))
        handle.write("증인(`textbox_sample`)과 골든 4문서는 뺐다 — "
                     "골든은 이미 정답지가 있다.\n\n")
        handle.write("**정답 칸은 사람이 채운다.** 원본을 Word 로 열어 "
                     "보고 적는다.\n\n")
        handle.write("| 집단 | 분류 | 층 크기 | 뽑은 문서 | 줄 | 파일 |\n")
        handle.write("|---|---|---:|---|---:|---|\n")
        for group, kind, size, lines, name, path in index:
            handle.write("| %s | %s | %d | `%s` | %d | `%s` |\n"
                         % (group, kind, size, os.path.basename(path)[:34],
                            lines, name))
        handle.write("\n판정표 %d개 · 줄 %d\n" % (len(index), total))
        for path, why in broke:
            handle.write("\n실패 `%s` — %s\n" % (path, why))

    print("판정표 %d개 · 줄 %d · 실패 %d" % (len(index), total, len(broke)))
    print("색인 %s" % where)
    for group in GROUPS:
        for kind in KINDS:
            pool = strata.get((group, kind), ())
            print("   %-4s %-8s 층 %4d → %d"
                  % (group, kind, len(pool),
                     min(len(pool), args.per)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
