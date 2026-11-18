# -*- coding: utf-8 -*-
"""DLA·IR₁ 산출물을 사람이 검토할 수 있게 찍는다.

**Emitter 가 아니다** — Markdown 은 `word2md.emit` 이 만들고 `regen_md.sh` 가
`08_output/md/` 에 쓴다. 이 파일이 찍는 것은 그 앞 단계인 **정제된 태그
열**(DLA)과 **논리 트리**(IR₁)이고, 라벨이 왜 그렇게 붙었는지 눈으로 보려고
둔다.

**검사 입력이 아니다** (D-23). `04_check/` 는 변환을 그 자리에서 돌린다.
여기 찍힌 것이 지금 코드의 출력과 같은지는 `04_check/output.py` 가 본다.

    PYTHONPATH=03_src python3 08_output/emit.py
"""

from __future__ import annotations

import glob
import os
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import materialize, parse                 # noqa: E402
from word2md.dla import pipeline, walk                 # noqa: E402
from word2md.ir1 import tree                           # noqa: E402

HERE = os.path.join(ROOT, "08_output")


def _tree_lines(node, depth, out):
    for member in node.members:
        if isinstance(member, tree.Group):
            head = ("h%d" % member.level) if member.level else member.detail
            out.append("%s[%s] %s %s" % ("  " * depth, member.kind,
                                         member.head, head))
            _tree_lines(member, depth + 1, out)
        else:
            out.append("%s· %-24s %-10s %s"
                       % ("  " * depth, member.path, member.tag,
                          member.text[:44]))


def render(path: str) -> str:
    doc = parse.parse(path)
    out = pipeline.run(doc)
    lines = ["# %s" % os.path.basename(path), ""]

    stat = out.stats
    lines.append("## D0 전역 통계")
    lines.append("  body_size=%s  median_len=%s" % (stat.body_size,
                                                    stat.median_len))
    lines.append("  size_tiers=%s" % (stat.size_tiers,))
    lines.append("  space_tiers=%s" % (stat.space_tiers[:5],))
    lines.append("")

    lines.append("## 정제된 태그 열 — DLA 산출물 (%d개)" % len(out.refined))
    lines.append("  %-26s %-10s %-8s %-11s %-10s %3s  %s"
                 % ("경로", "태그", "갈래", "컨테이너", "출처", "증거", "글자"))
    for node in out.refined:
        lines.append("  %-26s %-10s %-8s %-11s %-10s %3d  %s"
                     % (node.path, node.tag, node.detail or "-",
                        node.container, node.provenance or "-",
                        node.evidence, node.text[:40]))
    lines.append("")

    lines.append("## 논리 트리 — IR₁")
    # **Materialize 를 거친다.** 검토용 산출물이 거치지 않으면 사람이 보는
    # 트리와 불변식이 보는 트리가 달라진다.
    done = materialize.apply(out.refined, out.tables, walk.tables(doc))
    if done.moves:
        lines.append("## 이동 기록 — Materialize (%d건)" % len(done.moves))
        for move in done.moves:
            lines.append("  %-26s %4d → %-4d %s"
                         % (move.id, move.before, move.after, move.reason))
        lines.append("")
    _tree_lines(tree.build(done.nodes), 1, lines)
    lines.append("")
    return "\n".join(lines) + "\n"


def main() -> int:
    found = sorted(p for p in glob.glob(
        os.path.join(ROOT, "00_test", "**", "*.docx"), recursive=True)
        if not os.path.basename(p).startswith("~$"))
    for path in found:
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path)[:-len(".docx")])
        text = render(path)
        target = os.path.join(HERE, case + ".dla.txt")
        with open(target, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
        print("  %-28s %5d줄" % (case[:28], text.count("\n")))
    print("%d개 문서" % len(found))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
