# -*- coding: utf-8 -*-
"""불변식 I1 · I2 · I3 · I4 · I6 — **정답지 없이 성립해야 한다.**

명세: `02_docs/spec/invariants.md`. I5′(선형 확장 불변)은 `04_check/order.py`
가 이미 한다.

패스별 TDD 는 하지 않는다. 합격 판정은 이 불변식과 정답지 채점뿐이다.

사용법:

    PYTHONPATH=03_src python3 04_check/invariants.py
"""

from __future__ import annotations

import collections
import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import ir0, parse                         # noqa: E402
from word2md.dla import pipeline, walk                 # noqa: E402
from word2md.ir1 import tree                           # noqa: E402

_DECLARED = ("schema", "style")


def _ir0_text(doc: ir0.Document) -> str:
    """IR₀ 의 글자를 문서 순서로 이어 붙인다. 공백을 깎지 않는다."""
    return "".join(site.text for site in walk.paragraphs(doc))


def _ir1_text(nodes) -> str:
    return "".join(node.text for node in nodes)


def _i1(doc, out) -> str:
    """텍스트 보존. 개수가 아니라 **이어붙인 글자**를 비교한다."""
    want = "".join(_ir0_text(doc).split())
    got = "".join(_ir1_text(out.refined).split())
    if want == got:
        return ""
    # 어디서 갈라지는지 알려준다 — 길이만 보고하면 찾을 수 없다
    cut = next((i for i in range(min(len(want), len(got)))
                if want[i] != got[i]), min(len(want), len(got)))
    return ("글자 %d → %d, 처음 어긋난 자리 %d: 원본 %r vs IR₁ %r"
            % (len(want), len(got), cut, want[cut:cut + 24],
               got[cut:cut + 24]))


def _i2(doc, out) -> str:
    """라벨 하나. 모든 문단과 표가 정확히 한 번."""
    seen = collections.Counter(node.path for node in out.refined)
    want = ([s.path for s in walk.paragraphs(doc)]
            + [t.path for t in walk.tables(doc)])
    missing = [p for p in want if seen[p] == 0]
    double = [p for p, n in sorted(seen.items()) if n > 1]
    stray = [p for p in sorted(seen) if p not in set(want)]
    bits = []
    if missing:
        bits.append("라벨 없음 %d개 %s" % (len(missing), missing[:3]))
    if double:
        bits.append("라벨 둘 이상 %d개 %s" % (len(double), double[:3]))
    if stray:
        bits.append("IR₀ 에 없는 경로 %d개 %s" % (len(stray), stray[:3]))
    return " · ".join(bits)


def _i3(doc, out) -> str:
    """선언을 추론이 덮지 않는다.

    `refined` 의 병합이 `heuristic` 라벨로 `schema`·`style` 라벨을 덮었다면
    위반이다. 확인하는 방법: 각 패스가 그 자리에 무엇을 붙였는지 세고, 선언
    라벨이 있는 자리의 최종 `provenance` 가 `heuristic` 이면 잡는다.
    """
    declared = set()
    for item in out.headings:
        if item.source != "inferred":
            declared.add(item.path)
    for item in out.captions:
        declared.add(item.path)              # D7a 는 전부 스타일 선언
    for item in out.tables:
        if item.source == "structural":
            declared.add(item.path)
    bad = [n.path for n in out.refined
           if n.path in declared and n.provenance not in _DECLARED]
    return ("선언이 추론에 덮임 %d개 %s" % (len(bad), bad[:3])) if bad else ""


def _i4(doc, out) -> str:
    """추적성. 모든 IR₀ 블록이 어떤 노드의 `src` 에 있다.

    DLA 단계에서는 `src = [path]` 로 1:1 이라 I2 와 겹친다. Materialize 의
    splice(1:N)·merge(N:1)가 들어오면 독립 검사가 된다.
    """
    covered = {node.path for node in out.refined}
    want = ([s.path for s in walk.paragraphs(doc)]
            + [t.path for t in walk.tables(doc)])
    lost = [p for p in want if p not in covered]
    return ("추적 안 되는 블록 %d개 %s" % (len(lost), lost[:3])) if lost else ""


def _i6(doc, out) -> str:
    """수준 건너뛰기. 트리를 세워 부모와 자식의 수준 차를 본다.

    보정하지 않는다 — 건너뛴 사실을 세어 보고한다 (명세: `attrs.corrected`).
    """
    root = tree.build(out.refined)
    skips = []

    def visit(node, parent_level):
        for member in node.members:
            if isinstance(member, tree.Group) and member.kind == "section":
                if member.level > parent_level + 1:
                    skips.append((member.head, parent_level, member.level))
                visit(member, member.level)
            elif isinstance(member, tree.Group):
                visit(member, parent_level)

    visit(root, 0)
    if not skips:
        return ""
    return "건너뜀 %d건 %s" % (len(skips),
                              ["%s %d→%d" % s for s in skips[:3]])


_CHECKS = (("I1 텍스트 보존", _i1), ("I2 라벨 하나", _i2),
           ("I3 선언 불변", _i3), ("I4 추적성", _i4),
           ("I6 수준 건너뛰기", _i6))


def main() -> int:
    docs = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))
    width = "  %-26s " + " ".join(["%-6s"] * len(_CHECKS))
    print(width % (("문서",) + tuple(name.split()[0] for name, _ in _CHECKS)))
    bad = collections.Counter()
    notes = []
    for path in docs:
        doc = parse.parse(path)
        out = pipeline.run(doc)
        marks = []
        for name, check in _CHECKS:
            note = check(doc, out)
            marks.append("OK" if not note else "**")
            if note:
                bad[name] += 1
                notes.append("     %s · %s — %s"
                             % (os.path.basename(path)[:22], name, note))
        print(width % ((os.path.basename(path)[:26],) + tuple(marks)))
    for line in notes:
        print(line)
    print()
    if bad:
        print("위반: %s" % ", ".join("%s %d문서" % kv for kv in bad.items()))
    else:
        print("불변식 I1 · I2 · I3 · I4 · I6 — 전부 만족 (%d문서)" % len(docs))
    print("I5′(선형 확장 불변)은 04_check/order.py 가 확인한다")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
