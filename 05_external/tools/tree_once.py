# -*- coding: utf-8 -*-
"""F-29 탐침 — IR₀ 의 모든 블록이 IR₁ 트리에 **정확히 한 번** 나타나는가.

    python3 05_external/tools/tree_once.py <경로...>     코퍼스 전수
    python3 05_external/tools/tree_once.py --witness      합성 증인

**측정 전용이다.** 제품 코드를 고치지 않는다. 고칠 때 이 두 몸을
`04_check/` 로 옮기는 것이 F-29 의 "넣을 검사" 다.

## 왜 합성 증인이 필요한가

우리 11문서는 **전부 통과한다** — `w:sdt` 로 감싼 본문 블록이 0건이다.
`04_check` 는 `00_test/**/*.docx` 만 보므로 (D-25) 이 검사는 우리 코퍼스에서
초록이고, 변이를 잡지 못한다. 그래서 기댓값을 **글자로 적은** 증인을 함께
둔다 (AGENTS.md §6.5).
"""
from __future__ import annotations

import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, materialize, parse                 # noqa: E402
from word2md.ir1 import tree                                # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

WITNESS = ["body[0]", "body[1]sdt[0]"]


def leaves(group, out):
    for member in group.members:
        if hasattr(member, "members"):
            leaves(member, out)
        else:
            out.append(member.path)
    return out


def once(doc):
    """(최종 열 경로, 트리 잎 경로)."""
    labels = pipeline.run(doc)
    done = materialize.apply(labels.refined, labels.tables,
                             walk.tables(doc), pages=labels.pages1)
    return ([node.path for node in done.nodes],
            leaves(tree.build(done.nodes), []))


def witness() -> int:
    """`w:sdt` 로 감싼 문단 하나. 기대는 **잎 둘, 각각 한 번**이다."""
    doc = ir0.Document(body=(
        ir0.Paragraph(inlines=(ir0.Run(text="바깥"),)),
        ir0.Sdt(blocks=(ir0.Paragraph(inlines=(ir0.Run(text="안쪽"),)),)),
    ), source="witness")
    seq, got = once(doc)
    print("최종 열 : %s" % seq)
    print("트리 잎 : %s" % got)
    print("기대    : %s  (둘 다 정확히 한 번)" % WITNESS)
    miss = [p for p in WITNESS if got.count(p) != 1]
    print("정확히 한 번이 아닌 경로: %s" % (miss or "없음"))
    print("증인 %s" % ("**실패 (Red)**" if miss else "통과 (Green)"))
    return 1 if miss else 0


def corpus(paths) -> int:
    sdt, part, other = {}, {}, {}
    for src in paths:
        try:
            seq, got = once(parse.parse(src))
        except BaseException as exc:                        # noqa: BLE001
            print("%-24s 실패 %s" % (os.path.basename(src)[:24], exc))
            continue
        want = collections.Counter(seq)
        have = collections.Counter(got)
        miss = sorted(p for p in want if have[p] != want[p])
        if not miss:
            continue
        name = os.path.basename(src)[:24]
        one = [p for p in miss if "sdt" in p and not p.startswith("word/")]
        two = [p for p in miss if p.startswith("word/")]
        rest = [p for p in miss if p not in one and p not in two]
        if one:
            sdt[name] = len(one)
        if two:
            part[name] = len(two)
        if rest:
            other[name] = rest[:3]
    print("## `w:sdt` 원인 (F-29) — %d문서 · 노드 %d"
          % (len(sdt), sum(sdt.values())))
    for key in sorted(sdt):
        print("   %-26s %d" % (key, sdt[key]))
    print()
    print("## 파트 안 표의 칸 (F-14) — %d문서 · 노드 %d"
          % (len(part), sum(part.values())))
    for key in sorted(part):
        print("   %-26s %d" % (key, part[key]))
    print()
    print("## 그 밖 — %d문서" % len(other))
    for key in sorted(other):
        print("   %-26s %s" % (key, other[key]))
    return 1 if (sdt or part or other) else 0


def main(argv) -> int:
    if argv and argv[0] == "--witness":
        return witness()
    return corpus(argv)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
