# -*- coding: utf-8 -*-
"""Q-72 · `q72_dump.py` 가 뜬 두 벌을 견준다 — **글자를 세 갈래로 센다**.

## §6.6 — 세 갈래를 **같은 표에** 찍는다

| 횟수 | 뜻 |
|---|---|
| **줄어든** | 앞에 있고 뒤에 없다 (**손실** 쪽) |
| 그대로 | 양쪽에 같은 횟수로 있다 |
| **늘어난** | 뒤에만 있다 (**중복·추가** 쪽) |

셈은 `.md` 글자 **다중집합의 차**다 (`collections.Counter` 뺄셈). **한 갈래가
0 이어도 칸을 비우지 않는다.**

이 도구는 글자의 **자리**를 묻지 않는다 — 어느 줄에서 줄었는지는 `--lines`
가 찍는 바뀐 줄 수까지만 본다.

## 분모를 함께 적는다

바뀐 문서 수를 **분모와 함께** 찍는다. 분모는 목록 파일 전체(331)와, 그
가운데 **또 다른 목록 파일에 든 것만**(`--subset`) 둘이다.

사용법:

    python3 -I 05_external/tools/q72_cmp.py \\
        --dump 앞=/tmp/q72/d331_s3 --dump 뒤=/tmp/q72/d331_shd \\
        --subset 05_external/results/Q22_paths.txt \\
        --prefix 00_test/

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import sys


def read_manifest(where: str):
    rows = {}
    head = []
    with io.open(os.path.join(where, "manifest.tsv"), encoding="utf-8") as fh:
        for line in fh:
            line = line.rstrip("\n")
            if line.startswith("#"):
                head.append(line)
                continue
            index, md, media, path = line.split("\t", 3)
            rows[index] = {"md": md, "media": media, "path": path}
    return rows, head


def md_text(where: str, index: str) -> str:
    with io.open(os.path.join(where, "md", "%s.md" % index),
                 encoding="utf-8") as fh:
        return fh.read()


def three_ways(before: str, after: str):
    """`(줄어든, 그대로, 늘어난)` — 글자 다중집합. 한 갈래가 0 이어도 센다."""
    one = collections.Counter(before)
    two = collections.Counter(after)
    gone = sum((one - two).values())
    more = sum((two - one).values())
    same = sum((one & two).values())
    return gone, same, more


def changed_lines(before: str, after: str):
    """`(바뀐 줄(앞), 바뀐 줄(뒤), 더해진 줄, 지워진 줄)`."""
    import difflib                                          # noqa: PLC0415
    a = before.split("\n")
    b = after.split("\n")
    rep_a = rep_b = add = rem = 0
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(
            None, a, b, autojunk=False).get_opcodes():
        if tag == "replace":
            rep_a += i2 - i1
            rep_b += j2 - j1
        elif tag == "insert":
            add += j2 - j1
        elif tag == "delete":
            rem += i2 - i1
    return rep_a, rep_b, add, rem


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--dump", action="append", default=[],
                    help="이름=<덤프 디렉터리>. 둘을 준다")
    ap.add_argument("--subset", default="", help="부분 분모 목록 파일")
    ap.add_argument("--prefix", default="00_test/",
                    help="셋째 분모 — 경로 접두사")
    args = ap.parse_args(argv)
    if len(args.dump) != 2:
        ap.error("--dump 를 둘 준다")
    pairs = []
    for one in args.dump:
        name, _, where = one.partition("=")
        pairs.append((name, where))
    (na, wa), (nb, wb) = pairs
    rows_a, head_a = read_manifest(wa)
    rows_b, head_b = read_manifest(wb)

    subset = set()
    if args.subset:
        with io.open(args.subset, encoding="utf-8") as fh:
            subset = {line.rstrip("\n") for line in fh if line.strip()}

    keys = sorted(set(rows_a) | set(rows_b))
    broke = [k for k in keys if rows_a[k]["md"] == "TERJIM"
             or rows_b[k]["md"] == "TERJIM"]
    live = [k for k in keys if k not in broke]
    moved = [k for k in live
             if rows_a[k]["md"] != rows_b[k]["md"]
             or rows_a[k]["media"] != rows_b[k]["media"]]

    out = []
    out.append("# Q-72 · `%s` → `%s`" % (na, nb))
    out.append("")
    for line in head_a + head_b:
        out.append("    %s" % line)
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 목록 전체 | %d |" % len(keys))
    out.append("| 변환이 터진 문서 (두 벌 모두 같다) | %d |" % len(broke))
    out.append("| 견준 문서 | %d |" % len(live))
    out.append("| **바뀐 문서** (`.md` 또는 미디어 `sha256`) | **%d** |"
               % len(moved))
    if subset:
        inside = [k for k in moved if rows_a[k]["path"] in subset]
        out.append("| 그 가운데 `%s` 안 (분모 %d) | **%d** |"
                   % (os.path.basename(args.subset), len(subset),
                      len(inside)))
    pre = [k for k in moved if rows_a[k]["path"].startswith(args.prefix)]
    pre_den = [k for k in keys if rows_a[k]["path"].startswith(args.prefix)]
    out.append("| 그 가운데 `%s` 안 (분모 %d) | **%d** |"
               % (args.prefix, len(pre_den), len(pre)))
    out.append("")

    out.append("## 글자 — **세 갈래를 같은 표에** (AGENTS §6.6)")
    out.append("")
    out.append("| # | 문서 | **줄어든 글자** | 그대로인 글자 | "
               "**늘어난 글자** | 길이 차 | 바뀐 줄(앞) | 바뀐 줄(뒤) | "
               "더해진 줄 | 지워진 줄 |")
    out.append("|---|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    tot = [0, 0, 0, 0]
    for key in moved:
        one = md_text(wa, key)
        two = md_text(wb, key)
        gone, same, more = three_ways(one, two)
        rep_a, rep_b, add, rem = changed_lines(one, two)
        tot[0] += gone
        tot[1] += same
        tot[2] += more
        tot[3] += len(two) - len(one)
        name = rows_a[key]["path"]
        if len(name) > 56:
            name = name[:52] + "…"
        out.append("| %s | `%s` | %d | %d | %d | %+d | %d | %d | %d | %d |"
                   % (key, name, gone, same, more, len(two) - len(one),
                      rep_a, rep_b, add, rem))
    if not moved:
        out.append("| — | **0문서** | 0 | 0 | 0 | +0 | 0 | 0 | 0 | 0 |")
    out.append("| **합** | %d문서 | **%d** | **%d** | **%d** | %+d | | | | |"
               % (len(moved), tot[0], tot[1], tot[2], tot[3]))
    out.append("")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
