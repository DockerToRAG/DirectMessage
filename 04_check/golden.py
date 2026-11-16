# -*- coding: utf-8 -*-
"""정답지 대조 — **차이를 분류해서** 보고한다.

"차이가 N 건" 이라는 수치는 아무것도 말하지 않는다. 고칠 것과 고치지 않기로
한 것과 아직 모르는 것이 섞여 있으면, 숫자가 내려가도 올라가도 뜻이 없다.

```text
결함        고쳐야 한다
의도적 차이   고치지 않기로 정했다 (`materialize.md` §3-0)
열린 질문    정답지에 근거가 없다 (`emitter.md` §3)
```

## 절 경로 정확도

유사도는 **글자**를 본다. 청킹에 중요한 것은 **각 문단이 어느 절에 속하는가**
이고, 유사도가 높아도 제목 하나가 어긋나면 그 아래 문단 전부의 소속이 틀린다.

그래서 문단마다 위쪽 제목의 스택을 경로로 만들어 대조한다.

```text
# 1. 개요 / ## 1.1 적용 범위   →  경로 ("1. 개요", "1.1 적용 범위")
```

**글자가 같은 문단끼리** 짝지어 비교한다. 짝이 없는 문단은 유사도가 이미
말하므로 여기서 세지 않는다.

사용법:

    PYTHONPATH=03_src python3 04_check/golden.py
"""

from __future__ import annotations

import difflib
import glob
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

_HEAD = re.compile(r"^(#{1,6})\s+(.*)$")
_MARK = re.compile(r"\*{1,3}|`|~~")

# 차이의 분류. **글자 조각으로 가른다** — 어느 줄이 어느 결정에 걸린 것인지
# 적어 두지 않으면 "차이 N 건" 이 다시 뜻을 잃는다.
KNOWN = (
    ("의도적 차이", "중첩 표 라벨의 열 머리글 (materialize.md §3-0)",
     ("· 내용)",)),
    ("열린 질문", "frontmatter 의 doc_id·revision·issued·classification "
                "(emitter.md §3 Q1)",
     ("doc_id:", "revision:", "issued:", "classification:")),
    ("의도적 차이", "장식 아이콘 유지 — 가를 선언 신호가 없다 "
                  "(materialize.md §3-0). 미디어 번호가 밀린다",
     ("media/img",)),
    ("열린 질문", "ind → 인용 블록 (emitter.md §3 Q5)", ("> ",)),
    ("열린 질문", "다중 대상 캡션의 자리 — 정답지는 첫 표 앞, 우리는 둘째 표 앞 "
                "(materialize.md §6-2)",
     ("표 4 및 표 5",)),
)


def _flat(text: str) -> str:
    return "".join(_MARK.sub("", unicodedata.normalize("NFC", text)).split())


def _paths(lines):
    """문단 → 그 문단 위쪽 제목의 경로."""
    stack = []
    out = []
    for line in lines:
        found = _HEAD.match(line.strip())
        if found:
            level = len(found.group(1))
            del stack[level - 1:]
            stack.append(_flat(found.group(2)))
            continue
        # **표 줄은 문단이 아니다.** 구분줄 `| --- | --- |` 은 문서마다
        # 같아서 글자로 짝지으면 엉뚱한 절에 붙는다 — 실측으로 절 경로
        # 어긋남 7건이 전부 이것이었다
        if line.lstrip().startswith("|"):
            continue
        body = _flat(line)
        if body:
            out.append((body, tuple(stack)))
    return out


def _section_score(golden: str, mine: str):
    want = dict(_paths(golden.splitlines()))
    got = _paths(mine.splitlines())
    hit = miss = 0
    wrong = []
    for body, path in got:
        if body not in want:
            continue
        if want[body] == path:
            hit += 1
        else:
            miss += 1
            if len(wrong) < 3:
                wrong.append((body[:26], want[body], path))
    return hit, miss, wrong


def _classify(hunk: str):
    for kind, why, needles in KNOWN:
        for needle in needles:
            if needle in hunk:
                return kind, why
    return "결함", ""


def _report(case: str, golden: str, mine: str) -> int:
    ratio = difflib.SequenceMatcher(None, golden, mine).ratio()
    hit, miss, wrong = _section_score(golden, mine)
    total = hit + miss
    print("══ %s" % case)
    print("   유사도         %.4f" % ratio)
    print("   절 경로 정확도   %d/%d = %.4f"
          % (hit, total, hit / total if total else 1.0))
    for body, want, got in wrong:
        print("      어긋남 %-26r" % body)
        print("         정답지 %s" % (" / ".join(want) or "(뿌리)"))
        print("         우리   %s" % (" / ".join(got) or "(뿌리)"))

    seen = {}
    flaws = 0
    for line in difflib.unified_diff(golden.splitlines(), mine.splitlines(),
                                     lineterm="", n=0):
        if line[:1] not in ("+", "-") or line[:3] in ("+++", "---"):
            continue
        kind, why = _classify(line[1:])
        key = (kind, why or line[1:40])
        seen[key] = seen.get(key, 0) + 1
        if kind == "결함":
            flaws += 1
    print("   차이 분류")
    for (kind, why), count in sorted(seen.items()):
        print("      %-10s %3d줄  %s" % (kind, count, why))
    if not seen:
        print("      없음")
    return flaws


CHECKS = (
    ("L2_complex_spec", "body[64] anchor — 글자 → 그림 → 캡션",
     ("실린더는 풋형 브래킷으로", "![그림 4. 풋형 장착 형식]",
      "*그림 4. 풋형 장착 형식*")),
    ("L2_complex_spec", "body[75] 중첩 표 6-1 과 참조 표시",
     ("(중첩 표 6-1 참조)", "**중첩 표 6-1**")),
    ("L1_naive_spec", "body[44] 그림·캡션 교차",
     ("![그림 3. 무작위 배치 (Layout A)]", "*그림 3. 무작위 배치 (Layout A)*",
      "![그림 4. 원형 배치 (Layout B)]", "*그림 4. 원형 배치 (Layout B)*")),
)


def _confirm(pages) -> int:
    print("══ 확인 목록 — σ 가 볼 수 없는 것 (`emitter.md` §5)")
    bad = 0
    for case, what, needles in CHECKS:
        page = pages.get(case, "")
        at = -1
        order = True
        for needle in needles:
            where = page.find(needle, at + 1)
            if where < 0:
                order = False
                break
            at = where
        print("   %-40s %s" % (what, "확인" if order else "**어긋남**"))
        bad += 0 if order else 1
    return bad


def main(argv=()) -> int:
    pages = {}
    flaws = 0
    for golden in sorted(glob.glob(os.path.join(ROOT, "00_test",
                                                "*.golden.md"))):
        case = os.path.basename(golden)[:-len(".golden.md")]
        mine = os.path.join(ROOT, "08_output", "md", case, case + ".md")
        if not os.path.exists(mine):
            print("%-20s 출력 없음 — 08_output/regen_md.sh 를 돌린다" % case)
            return 1
        with open(golden, encoding="utf-8") as handle:
            want = handle.read()
        with open(mine, encoding="utf-8") as handle:
            got = handle.read()
        pages[case] = got
        flaws += _report(case, want, got)
        print()
    bad = _confirm(pages)
    print()
    print("**학습 집합 기준이다.** 규칙을 만들 때 본 문서로 잰 값이고 "
          "일반화 성능이 아니다.")
    print("결함 %d줄 · 확인 목록 어긋남 %d건" % (flaws, bad))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
