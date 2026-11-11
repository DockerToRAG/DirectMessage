# -*- coding: utf-8 -*-
"""표 분류를 정답지로 채점한다.

## 기대값을 정답지에서 유도한다

표 목록을 손으로 적으면 정답지에 맞춘 하드코딩이 된다 (AGENTS.md §6.5).
그래서 **정답지의 GFM 표 개수**를 기대값으로 쓴다 — 정답지에 표로 남은
것이 곧 `data` 로 분류되어야 하는 것이다.

    정답지의 GFM 표 수  ==  `data` 라벨 수

양방향 오류를 다 잡는다. 데이터 표를 해체하면 `data` 수가 줄고, 레이아웃
표를 표로 남기면 늘어난다.

머리글 서명을 맞추는 방식은 쓰지 않는다 — 정답지는 `gridSpan` 을 전개하므로
(`L2_complex @17` 의 `| 항목 | 보어 (mm) | 보어 (mm) | 보어 (mm) |`) IR 의
2칸 머리글과 글자가 다르다. 그 차이는 정규화 층의 일이고 여기서 볼 것이
아니다.

`sample.docx` 는 정답지가 없으므로 채점하지 않고 라벨만 출력한다.

사용법:

    PYTHONPATH=03_src python3 04_check/tables.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                              # noqa: E402
from word2md.dla import tables, walk                   # noqa: E402

_SEPARATOR = re.compile(r"^\|[\s:|-]*-{3,}[\s:|-]*\|?\s*$")


def _golden_tables(path: str) -> int:
    """정답지의 GFM 표 개수. 구분선 줄을 센다."""
    with open(path, "r", encoding="utf-8") as handle:
        return sum(1 for line in handle if _SEPARATOR.match(line))


def _report(case: str, docx: str, expected=None) -> bool:
    doc = parse.parse(docx)
    labels = tables.classify(walk.tables(doc))
    data = [l for l in labels if l.kind == "data"]
    other = [l for l in labels if l.kind != "data"]

    print("── %s — 표 %d개 (data %d · 해체 %d) ──"
          % (case, len(labels), len(data), len(other)))
    for item in other:
        print("   %-22s %-16s %-11s %dx%d  %s"
              % (item.path, item.kind, item.source,
                 item.rows, item.cols, item.evidence))
    if expected is None:
        print("   정답지 없음 — 채점하지 않는다")
        return True
    ok = len(data) == expected
    print("   정답지 GFM 표 %d개  vs  data 라벨 %d개   %s"
          % (expected, len(data), "일치" if ok else "**불일치**"))
    return ok


def main() -> int:
    good = True
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if os.path.exists(docx):
            good &= _report(case, docx, _golden_tables(golden))
    extra = os.path.join(ROOT, "00_test", "sample", "sample.docx")
    if os.path.exists(extra):
        _report("sample", extra)
    print()
    print("정답지 있는 케이스: %s" % ("전부 일치" if good else "불일치 있음"))
    return 0 if good else 1


if __name__ == "__main__":
    raise SystemExit(main())
