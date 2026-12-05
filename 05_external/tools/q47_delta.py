# -*- coding: utf-8 -*-
"""두 판본의 출력을 견준다 — **세 갈래를 모두 센다** (AGENTS §6.6 · Q-47).

    python3 05_external/tools/q47_dump.py  <목록파일> <전 디렉터리>   # 수정 전 판본에서
    python3 05_external/tools/q47_dump.py  <목록파일> <후 디렉터리>   # 수정 후 판본에서
    python3 05_external/tools/q47_delta.py <목록파일> <전> <후>

## 세 갈래

글자의 **출력 횟수**를 한 방향만 세면 그 방향으로만 결론이 난다 (§6.6).
그래서 두 판본의 글자 중복집합을 양쪽으로 견주고 **세 칸을 늘 찍는다** —
한 갈래가 0 이어도 칸을 비우지 않는다.

    손실(0번)      전에 있고 후에 없다        후 − 전 이 음수인 몫
    정상(1번)      양쪽에서 같은 횟수         min(전, 후) 의 합
    중복(2번 이상)  후에 더 많이 나간다        후 − 전 이 양수인 몫

## 마크업을 빼는 자리가 한 벌이다

`04_check/emitted.py` 의 `_flat` 을 **그대로 쓴다** (import). 여기에 다시
적으면 두 벌이 되고 한쪽만 고쳐진다 — 이 저장소가 겪은 결함의 꼴이다
(D-97 · D-98).

바이트가 다른 문서는 **이름으로** 찍고, 마크업을 뺀 **줄**이 사라졌거나
생겼으면 그 줄을 함께 찍는다.
"""

from __future__ import annotations

import collections
import difflib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "04_check"))

import emitted                                              # noqa: E402

LIMIT = 40


def _read(path: str):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as handle:
        return handle.read()


def _flat_lines(text: str):
    """마크업을 뺀 줄. 빈 줄은 버린다 — `_flat` 이 공백을 지운다."""
    out = []
    for line in text.split("\n"):
        got = emitted._flat(line)
        if got:
            out.append(got)
    return out


def main(argv) -> int:
    if len(argv) < 3:
        print("사용: q47_delta.py <목록파일> <전 디렉터리> <후 디렉터리>")
        return 2
    listing, before, after = argv[0], argv[1], argv[2]
    with open(listing, encoding="utf-8") as handle:
        rel = [line.strip() for line in handle if line.strip()]

    same, differ, missing = 0, 0, 0
    lost, kept, dup = 0, 0, 0
    lines = []
    for index, one in enumerate(rel):
        raw_before = _read(os.path.join(before, "%04d.md" % index))
        raw_after = _read(os.path.join(after, "%04d.md" % index))
        if raw_before is None or raw_after is None:
            if raw_before is not None or raw_after is not None:
                lines.append("%s — 한쪽에만 출력이 있다 (전 %s · 후 %s)"
                             % (one, raw_before is not None,
                                raw_after is not None))
                differ += 1
            else:
                missing += 1
            continue
        if raw_before == raw_after:
            same += 1
        else:
            differ += 1
        text_before = raw_before.decode("utf-8")
        text_after = raw_after.decode("utf-8")
        count_before = collections.Counter(emitted._flat(text_before))
        count_after = collections.Counter(emitted._flat(text_after))
        for char in set(count_before) | set(count_after):
            here, there = count_before[char], count_after[char]
            kept += min(here, there)
            if there < here:
                lost += here - there
            elif there > here:
                dup += there - here
        if raw_before == raw_after:
            continue
        lines.append("%s — 바이트가 다르다" % one)
        gone = list(difflib.unified_diff(_flat_lines(text_before),
                                         _flat_lines(text_after),
                                         lineterm="", n=0))
        # **앞 두 줄은 파일 머리다.** 글자로 가리면 `---` 로 시작하는 본문
        # 줄이 머리로 오인돼 조용히 빠진다 (이 도구의 자기 점검에서 걸렸다)
        for entry in gone[2:][:LIMIT]:
            if entry.startswith("@@"):
                continue
            if entry.startswith("-"):
                lines.append("   줄어든 줄 %s" % entry[1:])
            elif entry.startswith("+"):
                lines.append("   늘어난 줄 %s" % entry[1:])

    print("목록 %d경로 · 양쪽에 출력 있음 %d · 양쪽에 없음 %d"
          % (len(rel), same + differ, missing))
    print("바이트 동일 %d문서 · 바이트 다름 %d문서" % (same, differ))
    print()
    print("── 글자의 출력 횟수 (세 갈래 · 마크업 뺀 글자) ──")
    print("   손실(0번)      %d" % lost)
    print("   정상(1번)      %d" % kept)
    print("   중복(2번 이상)  %d" % dup)
    print()
    if not lines:
        print("바뀐 문서 0개")
        return 0
    for line in lines[:400]:
        print(line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
