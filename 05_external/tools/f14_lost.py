# -*- coding: utf-8 -*-
"""F-14 — 파트 안 표의 칸이 트리에 없다. **출력 손실을 잰다.** 측정 전용.

    python3 05_external/tools/f14_lost.py <경로...>

`DEFECTS.md` §4 는 F-14 를 "출력에는 영향이 없으나 약속이 깨진다" 로 분류했다.
근거는 **머리말·꼬리말·주석을 내보내지 않는다**는 정책이다. 그런데 파트는
다섯이고 그중 **각주·미주는 글자가 출력에 나간다** (`[^1]: …`). 그래서 파트
종류별로 가른다.

    header · footer      정책으로 내보내지 않는다 → 손실이 아니다
    footnotes · endnotes `pen.footnotes` 로 **글자가 나간다** → 손실일 수 있다
    comments             내보내지 않는다

**비교 방법의 한계**: 앞 24자를 부분 문자열로 찾는다. 같은 글자가 문서 다른
자리에 있으면 "있다" 로 세므로 **손실을 낮게** 센다.

## 세는 갈래 — **손실 쪽만** (AGENTS.md §6.6)

0번(손실)은 센다. 1번과 **2번 이상(중복)은 세지 않는다** — 같은 자리에서
글자가 두 번 나가도 이 도구의 어느 칸에도 나타나지 않는다. 이 도구의 수로
말할 수 있는 것은 손실뿐이다.
"""
from __future__ import annotations

import collections
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import ir0, materialize, parse                 # noqa: E402
from word2md.ir1 import tree                                # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import word2md.__main__ as _cli                             # noqa: E402

PART = re.compile(r"^word/(\w+?)\d*\.xml")


def leaves(group, out):
    for member in group.members:
        if hasattr(member, "members"):
            leaves(member, out)
        else:
            out.append(member.path)
    return out


def main(argv) -> int:
    kinds = collections.Counter()
    chars = collections.Counter()
    gone = collections.Counter()
    gone_chars = collections.Counter()
    rows, docs = [], set()
    for src in argv:
        try:
            doc = parse.parse(src)
            labels = pipeline.run(doc)
            done = materialize.apply(labels.refined, labels.tables,
                                     walk.tables(doc), pages=labels.pages1)
        except BaseException:                               # noqa: BLE001
            continue
        want = collections.Counter(n.path for n in done.nodes)
        have = collections.Counter(leaves(tree.build(done.nodes), []))
        miss = [n for n in done.nodes
                if n.path.startswith("word/") and have[n.path] != want[n.path]]
        if not miss:
            continue
        name = os.path.basename(src)
        docs.add(name)
        markdown, _ = _cli.convert(src)
        here = collections.Counter()
        for node in miss:
            got = PART.match(node.path)
            kind = got.group(1) if got else "?"
            text = (node.text or "").strip()
            kinds[kind] += 1
            chars[kind] += len(text)
            here[kind] += 1
            if text and text[:24] not in markdown:
                gone[kind] += 1
                gone_chars[kind] += len(text)
        rows.append((name, dict(here), sum(here.values())))
    print("## 파트 안 표의 칸이 트리에 없는 문서 %d개" % len(docs))
    print()
    print("%-26s %6s  %s" % ("문서", "노드", "파트 종류별"))
    for name, here, total in sorted(rows, key=lambda x: -x[2]):
        print("%-26s %6d  %s" % (name[:26], total, here))
    print()
    print("## 파트 종류별 — 트리에 없는 노드와 글자")
    print("%-14s %8s %10s %10s %10s"
          % ("파트", "노드", "글자", "출력에 없음", "그 글자"))
    for kind in sorted(kinds):
        print("%-14s %8d %10d %10d %10d"
              % (kind, kinds[kind], chars[kind], gone[kind],
                 gone_chars[kind]))
    print("%-14s %8d %10d %10d %10d"
          % ("합", sum(kinds.values()), sum(chars.values()),
             sum(gone.values()), sum(gone_chars.values())))
    print()
    print("## 읽는 법")
    print("   `header`·`footer`·`comments` 는 **정책으로 내보내지 않는다** —")
    print("   그 노드가 트리에 없는 것은 약속(I1′·I2·I4)의 문제이고 출력")
    print("   손실이 아니다. `footnotes`·`endnotes` 는 글자가 출력에 나가므로")
    print("   거기서 '출력에 없음' 이 나오면 **진짜 손실**이다")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
