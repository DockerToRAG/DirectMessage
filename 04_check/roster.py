# -*- coding: utf-8 -*-
r"""검사기 목록 — **파일과 `AGENTS.md` §7 상시 묶음 목록이 한 벌인가** (Q-70).

## 왜 필요했는가

검사기를 세우고 §7 의 상시 묶음 목록(`for c in … ; do`)에 이름을 넣지 않으면
그 검사는 **아무 때도 켜지지 않는다.** 같은 자리에서 두 번 났다 —
`fullrow`(D-98 · Q-45)와 `startover`(Q-69). 둘 다 뒤늦게 사람이 찾았다.

"목록에 넣어라" 는 **글로 적힌 규칙이 두 번 다 막지 못했다.** 그래서 기계가
본다 (사용자 지시 2026-12-06).

## 보는 것

    set(04_check/*.py 의 이름) − 제외 목록   ==   set(§7 목록)

**양방향으로** 센다 (`AGENTS.md` §6.6) — 한 갈래가 0 이어도 칸을 비우지 않는다.

| 갈래 | 뜻 |
|---|---|
| 목록에 없는 파일 | 검사기를 세웠는데 아무 때도 켜지지 않는다 |
| 목록에만 있는 이름 | 목록이 검사기 아닌 것을 부른다 — `\|\| echo` 가 삼킨다 |
| 제외 목록에 파일이 없는 이름 | 제외 목록이 낡았다 |

## 제외 목록은 이름을 글자로 적는다

실패를 만들지 않는 출력 도구는 상시 묶음에 들지 않는다. 그 이름을 **글자로
적는다.** `return 1` 의 유무로 추론하면 `AGENTS.md` §3 이 적은 함정에 걸린다 —
`coarse`·`golden` 이 그 눈을 피했고, 거꾸로 `captions`·`numbering`·`order`·
`rels`·`tables` 는 `return 0 if … else 1` 꼴이라 그 글자가 아예 없다.
**목록이 근거다.**

## 파싱이 실패하면 빨간불이다

조용히 빈 집합을 내면 모든 파일이 "목록에 없음" 이 되거나 거꾸로 전부 통과한다.
그래서 다음을 **전부 실패로 낸다** — 블록이 없거나 둘 이상 · 줄 끝 `\` 이음이
파일 끝에서 끊김 · 닫는 줄이 `; do` 가 아님 · 이름 꼴이 아닌 낱말 · 빈 목록 ·
같은 이름이 두 번.

**읽은 파일의 자리와 파싱한 목록을 출력으로 찍는다** — 무엇을 읽었는지 보이지
않으면 이 검사를 믿을 수 없다. `AGENTS.md` 의 자리는 자기 `__file__` 에서
유도한다.

    PYTHONPATH=03_src python3 04_check/roster.py
"""

from __future__ import annotations

import glob
import os
import re
import sys
import textwrap
import unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENTS = os.path.join(ROOT, "AGENTS.md")
CHECK_DIR = os.path.join(ROOT, "04_check")

# 실패를 만들지 않는 출력 도구. **이름을 글자로 적는다** — 추론하지 않는다
EXCLUDE = ("dump_ir0", "style_effect")

HEAD = re.compile(r"^for c in\b(.*)$")
TAIL = re.compile(r"^(.*);\s*do\s*$")
NAME = re.compile(r"^[a-z][a-z0-9_]*$")

WRAP = 64


class ParseError(Exception):
    """§7 목록을 글자로 읽지 못했다. 빈 집합을 내는 대신 이것을 올린다."""


def parse_bundle(lines):
    """§7 의 `for c in … ; do` 에서 이름을 **적힌 순서대로** 꺼낸다.

    돌려주는 것은 (이름 목록, 첫 줄 번호, 닫는 줄 번호) 이고 줄 번호는 1부터다.
    """
    starts = [i for i, line in enumerate(lines) if HEAD.match(line)]
    if len(starts) != 1:
        raise ParseError("`for c in` 으로 시작하는 줄이 %d개다 — 하나여야 한다"
                         % len(starts))
    at = starts[0]
    first = at
    body = HEAD.match(lines[at]).group(1)
    parts = []
    while True:
        stripped = body.rstrip()
        if stripped.endswith("\\"):
            parts.append(stripped[:-1])
            at += 1
            if at >= len(lines):
                raise ParseError("줄 끝 `\\` 이음이 파일 끝에서 끊겼다 "
                                 "(%d번째 줄)" % (at,))
            body = lines[at]
            continue
        closed = TAIL.match(stripped)
        if closed is None:
            raise ParseError("닫는 줄이 `; do` 가 아니다 (%d번째 줄): %s"
                             % (at + 1, stripped[-40:] or "(빈 줄)"))
        parts.append(closed.group(1))
        break
    names = " ".join(parts).split()
    if not names:
        raise ParseError("목록이 비었다")
    for one in names:
        if NAME.match(one) is None:
            raise ParseError("검사기 이름 꼴이 아닌 낱말이 있다: %s" % one)
    twice = sorted({n for i, n in enumerate(names) if n in names[:i]})
    if twice:
        raise ParseError("같은 이름이 두 번 들어 있다: %s" % " ".join(twice))
    return names, first + 1, at + 1


def width(text):
    """동아시아 넓은 글자를 2칸으로 세어 표를 맞춘다."""
    return sum(2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
               for ch in text)


def pad(text, to):
    return text + " " * max(1, to - width(text))


def rows(subject, listed, files):
    """양방향을 (이름, 사유) 쌍으로 낸다. 빈 갈래도 칸을 비우지 않는다."""
    unlisted = [(n, "목록에 없다") for n in subject if n not in listed]
    extra = []
    for n in listed:
        if n in subject:
            continue
        if n in EXCLUDE:
            extra.append((n, "제외 목록에 있다 — 검사가 아니다"))
        else:
            extra.append((n, "04_check/%s.py 가 없다" % n))
    stale = [(n, "04_check/%s.py 가 없다" % n)
             for n in EXCLUDE if n not in files]
    return unlisted, extra, stale


def main():
    print("읽은 자리 — 자기 `__file__` 에서 ROOT 를 유도한다")
    print("  __file__   %s" % os.path.abspath(__file__))
    print("  ROOT       %s" % ROOT)
    print("  AGENTS.md  %s" % AGENTS)
    print("  검사기      %s" % CHECK_DIR)
    print()

    if not os.path.isfile(AGENTS):
        print("── §7 목록 파싱 실패 ──")
        print("   AGENTS.md 가 없다: %s" % AGENTS)
        print()
        print("파싱 실패 — 빨간불이다 (빈 집합을 내지 않는다)")
        return 1

    with open(AGENTS, encoding="utf-8") as fp:
        lines = fp.read().split("\n")
    try:
        listed, first, last = parse_bundle(lines)
    except ParseError as why:
        print("── §7 목록 파싱 실패 ──")
        print("   %s" % why)
        print()
        print("파싱 실패 — 빨간불이다 (빈 집합을 내지 않는다)")
        return 1

    print("§7 상시 묶음 목록 — AGENTS.md:%d-%d · 이름 %d개"
          % (first, last, len(listed)))
    for line in textwrap.wrap(" ".join(listed), WRAP):
        print("   %s" % line)
    print()

    files = sorted(os.path.basename(path)[:-3]
                   for path in glob.glob(os.path.join(CHECK_DIR, "*.py")))
    subject = [n for n in files if n not in EXCLUDE]
    print("04_check/*.py — 파일 %d개 · 제외 %d개 → 검사기 %d종"
          % (len(files), len(files) - len(subject), len(subject)))
    for line in textwrap.wrap(" ".join(subject), WRAP):
        print("   %s" % line)
    print("   제외: %s" % " ".join(EXCLUDE))
    print()

    unlisted, extra, stale = rows(subject, listed, files)
    print("── 양방향 (AGENTS.md §6.6) ──")
    print("%s %s" % (pad("갈래", 46), "건수"))
    print("-" * 52)
    for label, found in (("목록에 없는 파일 (아무 때도 켜지지 않는다)", unlisted),
                         ("목록에만 있는 이름 (검사가 아닌 것을 부른다)", extra),
                         ("제외 목록에 파일이 없는 이름 (목록이 낡았다)", stale)):
        print("%s %4d" % (pad(label, 46), len(found)))
    print()

    bad = unlisted + extra + stale
    if not bad:
        print("검사기 %d종 · 목록 %d개 · **어긋남 0건**"
              % (len(subject), len(listed)))
        print("04_check/ 의 파일과 AGENTS.md §7 목록이 한 벌이다.")
        return 0
    print("── 어긋남 ──")
    for name, why in bad:
        print("   %s — %s" % (pad(name, 12), why))
    print()
    print("어긋남 %d건 — 검사기 %d종 · 목록 %d개"
          % (len(bad), len(subject), len(listed)))
    return 1


if __name__ == "__main__":
    sys.exit(main())
