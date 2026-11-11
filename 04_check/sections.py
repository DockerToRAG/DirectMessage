# -*- coding: utf-8 -*-
"""D9 절 트리를 정답지와 불변식으로 잰다.

## 두 가지를 본다

**① 블록 보존 — 정답지가 필요 없다.** 최상위 블록이 트리에 **정확히 한 번**
나타나야 한다. 제목이면 노드로, 아니면 어느 노드의 `blocks` 에 한 번이다.
스택 알고리즘이 블록을 흘리거나 두 번 세면 여기서 잡힌다.

**② 부모 사슬 — 정답지에서 유도한다.** 정답지의 `#` 수준으로 **같은 스택
알고리즘**을 돌려 기대 트리를 만들고, 각 제목의 부모를 맞춘다. 수준만 맞추면
`1,2,3` 과 `1,3,2` 를 구별하지 못한다 — 트리 모양이 다른데 수준 열은 둘 다
"건너뜀 없음" 이다.

기대 트리를 **같은 알고리즘으로** 만드는 것이 걱정될 수 있다. 그러나 비교
대상은 알고리즘이 아니라 **입력**이다 — 한쪽은 정답지의 수준, 다른 쪽은 D3 가
IR₀ 에서 읽은 수준이다. 둘이 어긋나면 잡힌다.

`sample` 은 정답지가 없어 채점하지 않고 ①만 확인한다.

사용법:

    PYTHONPATH=03_src python3 04_check/sections.py
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                              # noqa: E402
from word2md.dla import pipeline, sections             # noqa: E402

_HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


def _gold_parents(path: str):
    """정답지의 `#` 수준으로 부모 사슬을 만든다. 같은 스택 알고리즘이다."""
    out = {}
    stack = [("", 0)]
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            match = _HEAD.match(line)
            if not match:
                continue
            level, text = len(match.group(1)), _norm(match.group(2))
            while len(stack) > 1 and stack[-1][1] >= level:
                stack.pop()
            out[text] = stack[-1][0]
            stack.append((text, level))
    return out


def _ir_parents(root):
    out = {}

    def visit(node, parent):
        for child in node.children:
            out[_norm(child.text)] = parent
            visit(child, _norm(child.text))

    visit(root, "")
    return out


def _blocks_once(doc, root):
    """최상위 블록이 트리에 정확히 한 번 나타나는가."""
    seen = collections.Counter()
    for node in root.walk():
        if node.heading:
            seen[node.heading] += 1
        for path in node.blocks:
            seen[path] += 1
    want = ["body[%d]" % n for n in range(len(doc.body))]
    missing = [p for p in want if seen[p] == 0]
    twice = [p for p, n in sorted(seen.items()) if n > 1]
    extra = [p for p in sorted(seen) if p not in set(want)]
    return missing, twice, extra


def _report(case, docx, golden):
    doc = parse.parse(docx)
    labels = pipeline.run(doc).headings
    root = sections.build(doc, labels)
    missing, twice, extra = _blocks_once(doc, root)
    dropped = sections.dropped(doc, labels)
    skipped = [n.heading for n in root.walk() if n.skipped]

    bad = bool(missing or twice or extra or dropped)
    line = ("  %-28s 블록 %3d · 제목 %2d · 깊이 %d · 건너뜀 %d"
            % (case, len(doc.body), len(labels),
               max((n.level for n in root.walk()), default=0), len(skipped)))
    if golden:
        want, got = _gold_parents(golden), _ir_parents(root)
        wrong = [(k, want[k], got.get(k)) for k in want
                 if got.get(k) != want[k]]
        line += " · 부모 %d/%d" % (len(want) - len(wrong), len(want))
        bad = bad or bool(wrong)
    else:
        wrong = []
        line += " · 정답지 없음"
    print(line + ("" if not bad else "   <<< 불일치"))
    for path in missing:
        print("     블록이 트리에 없음: %s" % path)
    for path in twice:
        print("     블록이 두 번: %s" % path)
    for path in extra:
        print("     모르는 경로: %s" % path)
    for path in dropped:
        print("     트리에 담지 못한 제목: %s" % path)
    for key, w, g in wrong:
        print("     부모 틀림: %-28s 정답=%r IR0=%r" % (key[:28], w, g))
    for path in skipped:
        print("     수준 건너뜀 기록: %s" % path)
    return not bad


def main() -> int:
    good = True
    print("── 블록 보존 + 부모 사슬 ──")
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            good &= _report(case, docx, golden)
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    for docx in sorted(found):
        base = os.path.basename(docx)
        if base.startswith("~$") or os.path.exists(docx[:-5] + ".golden.md"):
            continue
        good &= _report(base[:-5], docx, "")
    print()
    print("절 트리: %s" % ("전부 일치" if good else "불일치 있음"))
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
