# -*- coding: utf-8 -*-
"""제목 라벨을 정답지로 채점한다.

## 왜 경로를 따로 끄는가

실측: 정답지 네 문서의 제목 61개가 **전부 선언 경로를 가진다** (미선언 0).
그래서 추론 경로는 **맞출 대상이 0건**이고, 그대로는 채점할 수 없다.

선언 경로를 끄면 같은 정답지가 추론 경로의 정답지가 된다. 문서가 수준을
선언하지 않았을 때 서식과 글자만으로 어디까지 되찾는지를 재는 것이고,
`sample.docx` 처럼 정답지가 없는 실문서에서 기대할 수 있는 상한이다.

사용법:

    PYTHONPATH=03_src python3 04_check/headings.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                                    # noqa: E402
from word2md.dla import headings, stats, walk                # noqa: E402

_HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*$")


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


def _gold(path: str):
    found = {}
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            match = _HEAD.match(line)
            if match:
                found[_norm(match.group(2))] = len(match.group(1))
    return found


def _score(gold, labels):
    """일치 · 수준틀림 · 놓침 · 오탐."""
    got = {}
    for item in labels:
        got.setdefault(_norm(item.text), item.level)
    hit = sum(1 for k, v in gold.items() if got.get(k) == v)
    wrong = sum(1 for k, v in gold.items() if k in got and got[k] != v)
    missed = sum(1 for k in gold if k not in got)
    extra = sum(1 for k in got if k not in gold)
    return hit, wrong, missed, extra


def main() -> int:
    rows = []
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if not os.path.exists(docx):
            continue
        gold = _gold(golden)
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        stat = stats.measure(sites, doc.default_size)
        modes = (
            ("선언만", dict(declared=True, inferred=False)),
            ("추론만", dict(declared=False, inferred=True)),
            ("둘 다", dict(declared=True, inferred=True)),
        )
        for name, flags in modes:
            rows.append((case, name, len(gold),
                         *_score(gold, headings.label(sites, stat, **flags))))

    width = "%-17s %-6s %5s %5s %5s %5s %5s"
    print(width % ("케이스", "모드", "정답", "일치", "틀림", "놓침", "오탐"))
    for row in rows:
        print(width % row)

    print()
    for name in ("선언만", "추론만", "둘 다"):
        part = [r for r in rows if r[1] == name]
        print(width % ("합계", name, *(sum(r[i] for r in part)
                                       for i in range(2, 7))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
