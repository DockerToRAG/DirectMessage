# -*- coding: utf-8 -*-
"""정답지 대조 — **차이를 분류해서** 보고한다.

"차이가 N 건" 이라는 수치는 아무것도 말하지 않는다. 고칠 것과 고치지 않기로
한 것과 아직 모르는 것이 섞여 있으면, 숫자가 내려가도 올라가도 뜻이 없다.

```text
결함         분류되지 않았다 — **원인을 모른다**
알려진 결함    고쳐야 하지만 지금 못 고친다 (근거가 부족하다)
의도적 차이    고치지 않기로 **정했다** (근거와 비용이 있다)
열린 질문     정답지에 근거가 없다 (`emitter.md` §3)
```

**알려진 결함과 의도적 차이를 가르는 것이 이 표의 핵심**이다. 앞은 정답지가
옳고 우리가 틀린 것, 뒤는 다르지만 우리 쪽에 근거가 있는 것이다. 섞으면
"차이 N 건" 이 다시 뜻을 잃는다.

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

# **검사 입력을 산출물에서 끊는다** (D-23). 변환을 그 자리에서 돌려
# 메모리에서 비교한다 — `08_output/` 은 사람이 보는 검토용이고, 그것을 입력으로
# 쓰면 **낡은 출력을 채점하고도 통과**한다 (실측: `*.dla.txt` 3개가 dla-v1.2
# 이후 낡은 채 커밋돼 있었다).
from word2md.__main__ import convert                 # noqa: E402

# 이미지 참조의 **번호**. 비교 전에 지운다 — 아이콘 하나를 유지하면 뒤
# 번호가 전부 한 칸씩 밀려 **그림 줄 전체가 차이로 번진다**. 실측:
# `L1_spec02` 에서 아이콘 1 개 때문에 16 줄이 차이로 집계됐다.
#
# 번호를 지워도 숨는 것이 없다 — 어느 그림이 어느 바이트인지는 하네스의
# **자산 지표**가 본다 (현재 6/6 · 7/7 · 4/4). 정답지와의 차이에서 묻는 것은
# "그림이 그 자리에 있는가" 이고 번호는 그 답이 아니다.
_IMAGE_N = re.compile(r"(media/img)\d+(\.\w+)")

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
    ("의도적 차이", "수식의 두 글자 이름 — 정답지가 일관되지 않다 "
                  "(materialize.md §3-0)",
     ("tau_{x y}", "overline{A B}", "tau_{xy}", "overline{AB}")),
    ("의도적 차이", "중첩 표 라벨의 열 머리글 (materialize.md §3-0)",
     ("중첩 표 6-1**",)),
    ("알려진 결함", "다중 대상 캡션 — 정답지는 첫 표 앞, 우리는 둘째 표 앞 "
                 "(recursion_contract.md §6-2). **의도적 차이가 아니다**",
     ("표 4 및 표 5",)),
    # 쪽 표식은 **정답지에 없는 요소를 우리가 더한** 것이다 (D-35). 정답지는
    # 손으로 쓴 오라클이고 이 요소를 모른다 — 분류되지 않은 "결함" 이 아니라
    # 의도적 차이다.
    #
    # **골든을 고치지 않는다.** 네 정답지 문서는 전부 캐시가 없어
    # `estimated` 이고, CE 관문이 1/49 로 실패했으므로 **쪽 자리가 검증된
    # 바가 없다.** 검증 안 된 추정값을 오라클에 넣으면 나중에 추정기를
    # 고칠 때 회귀와 개선을 가를 기준이 사라진다.
    #
    # 하네스 점수는 `L1_naive_spec` 에서 0.955 → 0.954 로 내려간다.
    # `harness/` 는 수정 금지(AGENTS.md §2.4)이므로 그대로 두고, 사유를
    # `DECISIONS.md` 의 "현재 수치" 에 적었다.
    ("의도적 차이", "쪽 표식 `[Page_n]` — 정답지에 없는 요소를 더했다 "
                  "(D-35). 골든은 고치지 않는다 — 쪽 자리가 미검증이다",
     ("[Page_",)),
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


def _renumber(text: str) -> str:
    """이미지 참조의 번호를 지운다. 차이 분류에만 쓴다."""
    return _IMAGE_N.sub(r"\1#\2", text)


def _report(case: str, golden: str, mine: str) -> int:
    # **유사도는 원문으로 잰다.** 번호를 지우면 수치가 과거와 비교되지 않고,
    # 번호가 밀린 것도 출력의 사실이다
    ratio = difflib.SequenceMatcher(None, golden, mine).ratio()
    # **차이 분류는 번호를 지운 글로 한다.** 원인 하나가 줄 여럿으로 번지면
    # 분류 건수가 원인의 크기를 말하지 못한다
    golden, mine = _renumber(golden), _renumber(mine)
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

    rows = [line for line in
            difflib.unified_diff(golden.splitlines(), mine.splitlines(),
                                 lineterm="", n=0)
            if line[:1] in ("+", "-") and line[:3] not in ("+++", "---")]
    # **짝을 찾아 분류를 물려받는다.**
    #
    # 한쪽이 다른 쪽을 품고 있으면 그 차이는 **앞뒤가 붙거나 떨어진 것**이고,
    # 분류는 긴 쪽이 말한다. 실측으로 필요했다 — 아이콘을 유지하면 우리 줄은
    # `![](media/img007.png) **공급 전압이…**` 로 `media/img` 에 걸리는데
    # 정답지 줄은 `**공급 전압이…**` 라 걸리지 않아 결함으로 세어졌다.
    # **같은 차이가 양쪽에서 다르게 분류되면 수치가 거짓이 된다.**
    tagged = []
    for line in rows:
        if not line[1:].strip():
            # **빈 줄은 내용이 아니다.** 블록이 옮겨지면 그 앞뒤 빈 줄이
            # 함께 움직여 diff 에 나타난다. 글자가 없으므로 세지 않는다
            continue
        kind, why = _classify(line[1:])
        tagged.append([line, kind, why])
    for item in tagged:
        if item[1] != "결함":
            continue
        body = item[0][1:].strip()
        if not body:
            continue
        for other, kind, why in tagged:
            if kind == "결함" or other[:1] == item[0][:1]:
                continue
            mate = other[1:].strip()
            if body and (body in mate or mate in body):
                item[1], item[2] = kind, why
                break

    seen = {}
    flaws = 0
    for line, kind, why in tagged:
        key = (kind, why or line[1:40])
        seen[key] = seen.get(key, 0) + 1
        if kind == "결함":
            flaws += 1
    print("   차이 분류")
    for (kind, why), count in sorted(seen.items()):
        print("      %-11s %3d줄  %s" % (kind, count, why))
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
        src = os.path.join(ROOT, "00_test", case + ".docx")
        if not os.path.exists(src):
            print("%-20s 입력 .docx 가 없다" % case)
            return 1
        with open(golden, encoding="utf-8") as handle:
            want = handle.read()
        got, _ = convert(src)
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
