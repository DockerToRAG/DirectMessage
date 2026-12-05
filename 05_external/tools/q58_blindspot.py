# -*- coding: utf-8 -*-
"""Q-58 · Q-22 의 **측정 불가**가 번호 꼴의 증상을 가리고 있는가.

## 왜 있는가

Q-22 는 `DN` 라벨이 출력에 닿았는지를 **출력 글자를 찾아** 판정했고
(`n4_rest.ahead`), 꼬리 조각이 짧거나 출력에 없으면 **측정 불가**로
남겼다. 측정이 안 되는 자리에 증상이 있으면 보이지 않는다 — Q-58 카드
전제 3 이 그 걱정이다.

이 도구는 **같은 문단들을 두 측정으로 나란히** 놓는다.

    세로축  Q-22 의 갈래 (`q22_numloss.STATE` · 측정 불가 셋을 포함한다)
    가로축  표지 치환으로 센 출력 횟수 (`q58_numshape` · 0번 / 1번 / 2번 이상)

표지 치환에는 **측정 불가가 없다** — 표지는 쪼개지지 않으므로 모든 문단이
세 갈래 가운데 하나에 들어간다. 그래서 세로축의 측정 불가 줄을 가로로
읽으면 **그 자리에 무엇이 있었는지**가 드러난다.

갈래 ㉮(자리표시 2개 이상) · ㉯(선언에 `)`)는 `q58_numshape.classes` 가
선언만 보고 가른다.

    python3 -I 05_external/tools/q58_blindspot.py --paths <목록>

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

import q22_numloss as Q22                                   # noqa: E402
import q58_numshape as Q58                                  # noqa: E402

BLIND = (Q22.SHORT, Q22.ABSENT, Q22.UNCOMPARABLE)


def run(paths):
    out = []
    pairs = []
    broke = []
    read = 0
    for docx in paths:
        try:
            rows, _n0, _n1, _count = Q58.measure(docx)
            got = Q22.measure(docx)
        except Exception as exc:                            # noqa: BLE001
            broke.append((docx, "%s: %s" % (type(exc).__name__, exc)))
            continue
        read += 1
        state = {item["path"]: item["state"] for item in got["rows"]}
        for row in rows:
            pairs.append((row, state.get(row.path, "(Q-22 분모 밖)")))

    out.append("# Q-58 · Q-22 의 측정 불가가 무엇을 가리고 있었나")
    out.append("")
    out.append("| | 값 |")
    out.append("|---|---:|")
    out.append("| 받은 경로 | %d |" % len(paths))
    out.append("| 두 측정 모두 읽은 문서 | %d |" % read)
    out.append("| 실패 | %d |" % len(broke))
    out.append("| 맞춘 문단 (글자 있고 글머리표 아닌 `DN` 라벨) | %d |"
               % len(pairs))
    for docx, why in broke:
        out.append("- 실패 `%s` — %s" % (docx, why))

    axes = Q58.AXES
    order = list(Q22.STATE) + ["(Q-22 분모 밖)"]
    out.append("")
    out.append("## 1. Q-22 갈래 × 표지 치환 출력 횟수")
    out.append("")
    out.append("| Q-22 갈래 | " + " | ".join(axes) + " | 합 | 문서 |")
    out.append("|---|" + "---:|" * (len(axes) + 2))
    grid = collections.Counter()
    docs = collections.defaultdict(set)
    for row, state in pairs:
        grid[(state, Q58._axis(row.seen))] += 1
        docs[state].add(row.docx)
    for state in order:
        cells = [grid.get((state, axis), 0) for axis in axes]
        if not any(cells):
            continue
        out.append("| %s | %s | %d | %d |"
                   % (state, " | ".join(str(x) for x in cells), sum(cells),
                      len(docs[state])))

    out.append("")
    out.append("## 2. Q-22 의 **측정 불가** 자리에 무엇이 있었나")
    out.append("")
    blind = [(r, s) for r, s in pairs if s in BLIND]
    out.append("| Q-22 갈래 | 문단 | 문서 | 표지 0번 | 표지 1번 | 표지 2번 이상 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for state in BLIND:
        mine = [r for r, s in blind if s == state]
        out.append("| %s | %d | %d | %d | %d | %d |"
                   % (state, len(mine), len({r.docx for r in mine}),
                      sum(1 for r in mine if r.seen == 0),
                      sum(1 for r in mine if r.seen == 1),
                      sum(1 for r in mine if r.seen >= 2)))

    out.append("")
    out.append("## 3. 측정 불가 안의 갈래 ㉮ · ㉯")
    out.append("")
    out.append("| 갈래 | 측정 불가 문단 | 문서 | 표지 0번 | 표지 1번 | 표지 2번 이상 |")
    out.append("|---|---:|---:|---:|---:|---:|")
    for key, name in (("ㄱ", "㉮ 여러 단계"), ("ㄴ", "㉯ 닫는 괄호")):
        mine = [r for r, s in blind if key in Q58.classes(r.lvl_text)]
        out.append("| %s | %d | %d | %d | %d | %d |"
                   % (name, len(mine), len({r.docx for r in mine}),
                      sum(1 for r in mine if r.seen == 0),
                      sum(1 for r in mine if r.seen == 1),
                      sum(1 for r in mine if r.seen >= 2)))

    out.append("")
    out.append("## 4. 두 측정이 어긋나는 자리")
    out.append("")
    out.append("Q-22 가 `출력 앞자리에 라벨이 있다` 로 본 것을 표지가 0번으로 세거나,")
    out.append("Q-22 가 `(다)` 로 본 것을 표지가 1번 이상으로 센 자리다.")
    out.append("")
    clash = [(r, s) for r, s in pairs
             if (s == Q22.SHOWN and r.seen == 0)
             or (s == Q22.MISSING and r.seen >= 1)]
    out.append("| 어긋남 | 문단 | 문서 |")
    out.append("|---|---:|---:|")
    out.append("| `출력 앞자리에 라벨이 있다` 인데 표지 0번 | %d | %d |"
               % (sum(1 for r, s in clash if s == Q22.SHOWN),
                  len({r.docx for r, s in clash if s == Q22.SHOWN})))
    out.append("| `(다)` 인데 표지 1번 이상 | %d | %d |"
               % (sum(1 for r, s in clash if s == Q22.MISSING),
                  len({r.docx for r, s in clash if s == Q22.MISSING})))
    out.append("")
    for row, state in clash[:40]:
        out.append("- `%s` `%s` Q-22=%s 표지=%d 선언 %r 라벨 %r"
                   % (row.docx, row.path, state, row.seen, row.lvl_text,
                      row.text))
        out.append("  출력: %r" % row.line)

    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docx", nargs="*")
    ap.add_argument("--paths", help="경로 목록 파일. 공백 든 이름 때문에 있다")
    args = ap.parse_args(argv)

    paths = list(args.docx)
    if args.paths:
        with io.open(args.paths, encoding="utf-8") as handle:
            paths += [x.rstrip("\n") for x in handle if x.strip()]
    sys.stdout.write(run(paths))
    return 0


if __name__ == "__main__":
    sys.exit(main())
