# -*- coding: utf-8 -*-
"""`numbering.xml` 조회가 실제로 쓸 만한지 정답지로 잰다.

## 왜 이 측정이 필요한가

선언이 풍부해도 **Markdown 이 받아주는 구별은 적다.** 실측으로 확인한 것:

    선언 ganada  '%1.'   →  정답지 `1. 제품명 및 형식`     ← 가. 가 아니다
    선언 decimal '[%1]'  →  정답지 `1. ECSS-Q-ST-60C …`   ← [1] 이 아니다
    선언 decimal '%1)'   →  (sample, 정답지 없음)

Markdown 에 순서 목록 문법이 하나뿐이므로 `ganada`·`[%1]`·`%1)` 이 전부 `1.`
로 붕괴한다. 그래서 `numbering.xml` 에서 **출력에 쓰이는 정보는 1 비트**다 —
불릿인가 순서인가.

그 1 비트는 다른 데서 얻을 수 없다. 번호 글자가 본문에 없으므로(실측: 목록
문단 전부 `w:t` 에 번호 없음) 이 파일을 안 읽으면 `- 항목` 과 `1. 항목` 을
구별할 방법이 **아예 없다.**

이 스크립트는 그 1 비트의 정확도를 센다. 나머지 선언은 참조용으로 남긴다.

사용법:

    PYTHONPATH=03_src python3 04_check/numbering.py
"""

from __future__ import annotations

import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import parse                            # noqa: E402
from word2md.dla import walk                         # noqa: E402

_BULLET = re.compile(r"^\s*[-*+]\s+(.+?)\s*$")
_ORDERED = re.compile(r"^\s*\d+[.)]\s+(.+?)\s*$")


def _norm(text: str) -> str:
    return "".join(text.split()).replace("**", "").replace("*", "")


def _gold(path: str):
    """정답지의 목록 줄 → 'bullet' | 'ordered'."""
    found = {}
    with open(path, "r", encoding="utf-8") as handle:
        for line in handle:
            match = _BULLET.match(line)
            if match:
                found.setdefault(_norm(match.group(1)), "bullet")
                continue
            match = _ORDERED.match(line)
            if match:
                found.setdefault(_norm(match.group(1)), "ordered")
    return found


def main() -> int:
    width = "%-17s %6s %7s %6s %6s %6s"
    print(width % ("케이스", "목록", "정답대조", "일치", "틀림", "조회실패"))
    total = [0, 0, 0, 0, 0]
    detail = []
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        docx = os.path.join(ROOT, "00_test", case + ".docx")
        if not os.path.exists(docx):
            continue
        gold = _gold(golden)
        lists = hit = miss = unknown = paired = 0
        for site in walk.paragraphs(parse.parse(docx)):
            num = site.para.numbering
            if num is None:
                continue
            lists += 1
            if not num.fmt and not num.lvl_text:
                unknown += 1
                continue
            want = gold.get(_norm(site.text))
            if want is None:
                continue                  # 정답지에서 그 줄을 못 찾았다
            paired += 1
            got = "bullet" if num.fmt == "bullet" else "ordered"
            if got == want:
                hit += 1
            else:
                miss += 1
                detail.append((case, got, want, num.fmt, num.lvl_text,
                               site.text.strip()[:34]))
        print(width % (case, lists, paired, hit, miss, unknown))
        for i, v in enumerate((lists, paired, hit, miss, unknown)):
            total[i] += v

    print()
    print(width % ("합계", *total))
    for row in detail:
        print("  틀림  %-17s 조회=%s 정답=%s (%s %r)  %s" % row)
    print()
    print("불릿/순서 1비트 정확도: %s"
          % ("%d/%d" % (total[2], total[1]) if total[1] else "대조 없음"))
    return 0 if total[3] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
