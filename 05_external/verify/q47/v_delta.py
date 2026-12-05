# -*- coding: utf-8 -*-
"""Q-47 검증 — 두 판본의 출력을 견준다. **제품을 import 하지 않는다.**

    python3 05_external/verify/q47/v_delta.py <목록파일> <전> <후>

## 세 갈래를 모두 센다 (AGENTS §6.6)

마크업을 뺀 **글자의 중복집합**을 전후로 견주고 세 칸을 늘 찍는다. 한
갈래가 0 이어도 칸을 비우지 않는다.

    손실(0번)      전에 있고 후에 없다        `전 − 후` 의 양수 몫
    정상(1번)      양쪽에서 같은 횟수         `min(전, 후)` 의 합
    중복(2번 이상)  후에 더 많이 나간다        `후 − 전` 의 양수 몫

## 마크업을 빼는 코드가 **따로다**

`04_check/emitted.py` 의 `_flat` 을 쓰지 않는다 — 검증은 작업자가 쓴
자리와 **다른 코드**로 같은 답이 나오는지 보는 일이다. 두 판본 모두 제품
출력이므로 문자 정규화 차이는 양쪽에서 같이 일어나 상쇄된다.

바이트가 다른 문서는 **이름으로** 찍고, 마크업을 뺀 **줄**을 전후로 견줘
**줄어든 줄**과 **늘어난 줄**을 따로 나열한다 (verifier 규약 5).
"""

from __future__ import annotations

import collections
import difflib
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))

_IMAGE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
_LINK = re.compile(r"\[([^\]]*)\]\([^)]*\)")
_NOTE = re.compile(r"\[\^[^\]]+\]")
_MATH = re.compile(r"\$\$.*?\$\$|\$[^$\n]*\$", re.S)
_MARK = re.compile(r"\*+|~~|`+|<br>|\\(?=[|#>*+\-\[\]])")
_EDGE = re.compile(r"^\s*(#{1,6}\s*|>\s*|[-*+]\s+|\d+[.)]\s+)")
_PIPE = re.compile(r"\|")


def _flat(line: str) -> str:
    """한 줄에서 마크업을 뺀 글자. **공백을 전부 지운다.**"""
    out = unicodedata.normalize("NFC", line)
    out = _IMAGE.sub("", out)
    out = _LINK.sub(r"\1", out)
    out = _NOTE.sub("", out)
    out = _MATH.sub("", out)
    out = _EDGE.sub("", out)
    out = _PIPE.sub("", out)
    out = _MARK.sub("", out)
    return "".join(out.split())


def _lines(text: str):
    out = []
    for line in text.split("\n"):
        got = _flat(line)
        if got and not re.fullmatch(r"[-:]+", got):
            out.append(got)
    return out


def _read(path: str):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        return handle.read()


def main(argv) -> int:
    if len(argv) < 3:
        print("사용: v_delta.py <목록파일> <전> <후>")
        return 2
    listing, before, after = argv[0], argv[1], argv[2]
    with open(listing, encoding="utf-8") as handle:
        rel = [line.strip() for line in handle if line.strip()]

    same, differ, none, half = 0, 0, 0, 0
    lost, kept, dup = 0, 0, 0
    report = []
    for index, one in enumerate(rel):
        raw_before = _read(os.path.join(before, "%04d.md" % index))
        raw_after = _read(os.path.join(after, "%04d.md" % index))
        if raw_before is None and raw_after is None:
            none += 1
            report.append("%s — 양쪽에 출력이 없다" % one)
            continue
        if raw_before is None or raw_after is None:
            half += 1
            report.append("%s — 한쪽에만 출력이 있다 (전 %s · 후 %s)"
                          % (one, raw_before is not None,
                             raw_after is not None))
            continue
        text_before = raw_before.decode("utf-8")
        text_after = raw_after.decode("utf-8")
        count_before = collections.Counter(
            "".join(_lines(text_before)))
        count_after = collections.Counter("".join(_lines(text_after)))
        for char in set(count_before) | set(count_after):
            here, there = count_before[char], count_after[char]
            kept += min(here, there)
            lost += max(here - there, 0)
            dup += max(there - here, 0)
        if raw_before == raw_after:
            same += 1
            continue
        differ += 1
        report.append("%s — 바이트가 다르다" % one)
        gone = difflib.ndiff(_lines(text_before), _lines(text_after))
        for entry in gone:
            if entry.startswith("- "):
                report.append("   줄어든 줄 %s" % entry[2:])
            elif entry.startswith("+ "):
                report.append("   늘어난 줄 %s" % entry[2:])

    print("목록 %d경로 · 양쪽에 출력 있음 %d · 한쪽만 %d · 양쪽에 없음 %d"
          % (len(rel), same + differ, half, none))
    print("바이트 동일 %d문서 · 바이트 다름 %d문서" % (same, differ))
    print()
    print("── 글자의 출력 횟수 (세 갈래 · 마크업 뺀 글자) ──")
    print("   손실(0번)      %d" % lost)
    print("   정상(1번)      %d" % kept)
    print("   중복(2번 이상)  %d" % dup)
    print()
    print("── 줄어든 줄 · 늘어난 줄 (출력이 바뀐 문서 전부) ──")
    if not report:
        print("   없다")
    for line in report[:400]:
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
