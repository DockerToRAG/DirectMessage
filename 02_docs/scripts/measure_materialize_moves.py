# -*- coding: utf-8 -*-
"""Materialize 예상 이동 건수. **측정만 한다.**

해석은 `02_docs/spec/materialize.md` §3·§4 에 있다. 제품 코드가 아니므로
`03_src` 에 두지 않고, 게이트가 아니므로 `04_check` 에도 두지 않는다.

    PYTHONPATH=03_src python3 -I 02_docs/scripts/measure_materialize_moves.py

Q1(표 캡션을 표 위로)은 **정답지와 직접 대조**한다. 원본에서 표 아래인
캡션이 정답지에서 표 위로 갔는지를 센다 — 방향 관례만 보면 "아래에 있다" 는
알지만 "위로 가야 한다" 는 모른다.
"""

from __future__ import annotations

import collections
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                # noqa: E402
from word2md.dla import pipeline, walk                   # noqa: E402

_INDEX = re.compile(r"^(.*)\[(\d+)\]$")
_BOLD = re.compile(r"^\*\*(.+?)\*\*$")
_ITALIC = re.compile(r"^\*([^*].*?)\*$")
_SEPARATOR = re.compile(r"^\|[\s:|-]*-{3,}[\s:|-]*\|?$")


def _place(path):
    found = _INDEX.match(path)
    return (found.group(1), int(found.group(2))) if found else ("", -1)


def _norm(text):
    return "".join(text.split()).replace("**", "").replace("*", "")


def _docs():
    found = glob.glob(os.path.join(ROOT, "00_test", "**", "*.docx"),
                      recursive=True)
    return sorted(p for p in found
                  if not os.path.basename(p).startswith("~$"))


def _golden_side(path):
    """정답지에서 각 캡션이 대상의 **위**인가 아래인가.

    캡션 글자 → "above" | "below". 표는 굵게 한 줄, 그림은 기울임 한 줄이고
    빈 줄이 블록 경계다 (`04_check/captions.py` 와 같은 규칙).
    """
    if not os.path.exists(path):
        return {}
    with open(path, "r", encoding="utf-8") as handle:
        lines = [line.strip() for line in handle]

    def block(start, step):
        here = []
        index = start
        while 0 <= index < len(lines):
            if lines[index]:
                here.append(lines[index])
            elif here:
                break
            index += step
        return here

    found = {}
    for index, line in enumerate(lines):
        if not line:
            continue
        bold = _BOLD.match(line)
        if bold:
            below = block(index + 1, 1)
            above = block(index - 1, -1)
            if below and below[0].startswith("|"):
                found[_norm(bold.group(1))] = "above"   # 표가 아래 → 캡션이 위
            elif above and above[0].startswith("|"):
                found[_norm(bold.group(1))] = "below"
            continue
        italic = _ITALIC.match(line)
        if italic:
            above = block(index - 1, -1)
            if above and above[0].startswith("!["):
                found[_norm(italic.group(1))] = "below"
    return found


def main() -> int:
    rows = []
    q1 = collections.Counter()
    q1_detail = []

    for path in _docs():
        case = unicodedata.normalize("NFC",
                                     os.path.basename(path))[:-len(".docx")]
        doc = parse.parse(path)
        out = pipeline.run(doc)
        nodes = {node.path: node for node in out.refined}
        empty = {p for p, n in nodes.items()
                 if n.tag == "artifact" and n.detail == "empty"}
        gold = _golden_side(os.path.join(ROOT, "00_test",
                                         case + ".golden.md"))

        m2 = []
        for item in out.captions:
            if not item.target:
                continue
            box, here = _place(item.path)
            tbox, there = _place(item.target)
            if box != tbox:
                m2.append((item.path, item.target, "다른 컨테이너"))
                continue
            lo, hi = sorted((here, there))
            between = [i for i in range(lo + 1, hi)
                       if "%s[%d]" % (box, i) not in empty]
            if between:
                m2.append((item.path, item.target,
                           "사이 %d블록" % len(between)))

            # Q1 — 표 캡션이 원본에서 아래인데 정답지에서 위인가
            if item.kind != "table":
                continue
            side = "below" if here > there else "above"
            want = gold.get(_norm(item.text))
            if want is None:
                continue
            if side != want:
                q1[case] += 1
                q1_detail.append((case, item.path, side, want))

        m3 = [site.path for site in walk.paragraphs(doc)
              if site.para.anchored and site.para.text.strip()]
        kind = {item.path: item.kind for item in out.tables}
        m4 = [item.path for item in out.tables
              if ".r" in item.path
              and kind.get(re.sub(r"\.r\d+c\d+\[\d+\]$", "",
                                  item.path)) == "data"]
        rows.append((case, m2, m3, m4))

    print("%-26s %6s %6s %6s" % ("문서", "M2", "M3", "M4"))
    total = [0, 0, 0]
    for case, m2, m3, m4 in rows:
        print("%-26s %6d %6d %6d" % (case[:26], len(m2), len(m3), len(m4)))
        total = [total[0] + len(m2), total[1] + len(m3), total[2] + len(m4)]
    print("%-26s %6d %6d %6d" % ("합계", *total))
    print("   전체 이동 %d건" % sum(total))

    print()
    print("── 상세 ──")
    for case, m2, m3, m4 in rows:
        for a, b, why in m2:
            print("   M2  %-26s %-22s → %-22s %s" % (case[:26], a, b, why))
        for a in m3:
            print("   M3  %-26s %s" % (case[:26], a))
        for a in m4:
            print("   M4  %-26s %s" % (case[:26], a))

    print()
    print("── Q1: 원본에서 표 아래인데 정답지는 표 위인 캡션 ──")
    for case in sorted(q1):
        print("   %-26s %d건" % (case[:26], q1[case]))
    print("   합계 %d건" % sum(q1.values()))
    for case, path, side, want in q1_detail:
        print("      %-20s %-20s 원본=%-6s 정답지=%s"
              % (case[:20], path, side, want))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
