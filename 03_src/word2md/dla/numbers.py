# -*- coding: utf-8 -*-
"""DN — 자동 번호의 **글자**를 만든다. 라벨만 낸다 (S-1).

## 왜 추론이 아닌가

번호 글자는 선언된 사실에서 **결정론적으로 계산되는 값**이다. 재료는
`numbering.xml`(IR₀ 가 전사한 `Document.numbering_defs`)와 문단의
`numPr` 뿐이고, 고를 자리가 없다. 스타일 합성과 같은 성격이다.

## 실효 `numPr` — 문단 직접이 이긴다

문단이 직접 선언한 `w:numPr` 이 있으면 그것이고, 없으면 **스타일 사슬**이
건 것이다 (D-75). 전에는 뒤쪽을 아예 보지 못해 번호가 통째로 사라졌다 —
N-2 의 전체 손실 146건 가운데 131건이 그 경로다.

`numId = 0` 은 OOXML 에서 "상속된 번호를 끈다" 이므로 번호가 없다.

## 번호는 **글자에 붙는다**

글자가 없는 문단은 번호를 받지 않는다. 그러므로 카운터를 올리지도, 깊은
수준을 다시 시작시키지도 않는다 — **셈은 번호를 받은 문단만 센다.**
"글자가 없다" 는 런 글자를 이어 붙인 평문에 **공백 아닌 글자가 하나도
없는 것**이다.

이것은 DLA 자신의 정책이고 "뒤 단계가 그 문단을 버릴 것이기 때문" 이
아니다 — 뒤 단계의 판단을 여기서 되풀이하면 패스의 책임이 섞인다
(`AGENTS.md` §4).

## 카운터

수준마다 카운터를 둔다. 어떤 수준이 나오면 **그보다 깊은 수준은 다시
시작한다.** `w:lvlRestart` 가 있으면 그 지정을 따른다 — 값이 0 이면
다시 시작하지 않는다.

**카운터는 `numId` 마다 둔다.** ECMA-376 에서 `w:num` 하나가 목록 하나의
**실례**이고, 같은 `w:abstractNum` 을 가리켜도 서로 다른 실례다.

**그런데 `%n` 이 가리키는 수준을 자기 `numId` 가 아직 올리지 않았으면
채울 값을 찾아야 한다.** 차례는 넷이고, 앞의 것이 이긴다.

| | 쓰는 값 | 무엇인가 |
|---|---|---|
| ① | 자기 카운터 | 자기 `numId` 가 올린 값 |
| ② | 자기 `w:startOverride` | **자기 실례의 선언** |
| ③ | 형제의 카운터 | 같은 `w:abstractNum` 을 가리키는 다른 `w:num` 이 올린 값 |
| ④ | `w:start` 또는 1 | **추측** |

②가 ③을 이기는 까닭: `w:startOverride` 는 "이 실례의 그 수준은 이 값에서
시작한다" 고 **적힌 사실**이고, 형제가 올려 둔 값은 **다른 실례**의 사실이다.
전에 이 자리에 ②가 없어서 자기 선언이 묻혔다 (`1.1.2` 앞자리 소실).

③이 ④를 이기는 까닭: `w:start` 로 채우는 것은 선언된 사실이 아니라
**추측**인데, 형제가 올려 둔 값은 같은 추상 정의의 **그 수준**이 실제로
닿은 값이다. 자기 `numId` 가 그 수준을 올린 적이 있으면 **자기 것이
이긴다** (형제가 덮지 않는다).

같은 이유로 **깊은 수준의 재시작도 형제에게 전한다.** 얕은 수준이
올라갔으면 그 추상 정의의 깊은 수준은 전부 처음부터다 — 자기 `numId`
쪽만 지우면 형제가 장을 넘어 번호를 이어 간다.

③④ 는 Word 정답으로 확인했다 (`04_check/numcount.py` 증인 ①·④). 전에 이
자리에 "그 사이에 번호가 이어지는지는 확인하지 못했다 — `pc_productivity_vol3`
에 그 꼴이 없다" 고 적혀 있었는데 **그 문서에 그 꼴이 있었다.** ② 를 지키는
것은 증인 ⑨ 하나다 — 그 모양이 코퍼스에 없다.

`w:startOverride` 를 선언한 형제는 **잇지 않는다** — 카운터를 `numId`
마다 두는 것이 그 선언을 지킨다 (증인 ③).

## `lvlText` 의 `%n`

`%n` 은 **n 번째 수준**(1 부터)의 현재 카운터를 그 수준의 `numFmt` 로
쓴 값이다. `w:isLgl` 이 켜져 있으면 전부 십진수로 쓴다.

## 모르는 `numFmt`

십진수로 쓰고 **그 수를 라벨에 적는다**. 조용히 틀리지 않게 한다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional, Tuple

from .. import ir0
from .walk import Site

_PLACE = re.compile(r"%(\d)")

# 글자가 없는 번호. `w:numFmt` 가 `none` 이면 자리만 있고 글자가 없다
NO_TEXT = "none"
BULLET = "bullet"

# 한글 번호. **명세가 정한 차례이고 낱말 목록이 아니다** —
# `ganada` 는 한글 자모 차례, `chosung` 은 초성 차례다
_GANADA = "가나다라마바사아자차카타파하"
_CHOSUNG = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ"
# `decimalEnclosedCircle` — ①②③… 는 유니코드가 20개까지만 준다
_CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
_ROMAN = ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"),
          (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"),
          (5, "v"), (4, "iv"), (1, "i"))


@dataclasses.dataclass(frozen=True)
class NumberLabel:
    """문단 하나의 번호. `text` 가 비면 **보이지 않는 번호**다."""

    path: str
    text: str = ""
    depth: int = 0            # 자리표시 개수, 없으면 ilvl + 1
    source: str = ""          # direct | style
    num_id: str = ""
    ilvl: int = 0
    fmt: str = ""
    unknown_fmt: bool = False   # 모르는 `numFmt` 를 십진수로 썼다


def _roman(value: int) -> str:
    out = []
    for size, sign in _ROMAN:
        while value >= size:
            out.append(sign)
            value -= size
    return "".join(out)


def _letters(value: int, alphabet: str) -> str:
    """1 → a · 26 → z · 27 → aa. 차례가 떨어지면 되풀이한다."""
    if value <= 0:
        return ""
    out = []
    size = len(alphabet)
    while value > 0:
        value, rest = divmod(value - 1, size)
        out.append(alphabet[rest])
    return "".join(reversed(out))


def render(value: int, fmt: str) -> Tuple[str, bool]:
    """카운터 하나를 글자로. `(글자, 모르는 꼴인가)`."""
    if fmt in ("decimal", "", "decimalFullWidth", "decimalHalfWidth"):
        return str(value), False
    if fmt == "decimalZero":
        return "%02d" % value, False
    if fmt == "lowerLetter":
        return _letters(value, "abcdefghijklmnopqrstuvwxyz"), False
    if fmt == "upperLetter":
        return _letters(value, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), False
    if fmt == "lowerRoman":
        return _roman(value), False
    if fmt == "upperRoman":
        return _roman(value).upper(), False
    if fmt == "ganada":
        return _letters(value, _GANADA), False
    if fmt == "chosung":
        return _letters(value, _CHOSUNG), False
    if fmt == "decimalEnclosedCircle":
        if 1 <= value <= len(_CIRCLED):
            return _CIRCLED[value - 1], False
        return str(value), False
    return str(value), True


def effective(para: ir0.Paragraph) -> Optional[Tuple[str, int, str]]:
    """실효 `numPr` — `(numId, ilvl, 출처)`. 없으면 `None`.

    **문단 직접이 스타일 사슬을 이긴다.** 가까운 선언이 이기는 것은
    `size`·`bold` 와 같은 규칙이다.
    """
    num = para.numbering
    if num is not None:
        return num.num_id, num.level, "direct"
    ident = getattr(para.style, "num_id", None)
    if ident is None:
        return None
    ilvl = getattr(para.style, "num_ilvl", None)
    return ident, int(ilvl or 0), "style"


def _defs(doc: ir0.Document):
    return {one.num_id: one for one in doc.numbering_defs}


def label(doc: ir0.Document,
          sites: Tuple[Site, ...]) -> Tuple[NumberLabel, ...]:
    """번호 라벨을 문서 순서로 낸다. **출력을 바꾸지 않는다.**"""
    defs = _defs(doc)
    # numId → ilvl → 카운터
    counter: Dict[str, Dict[int, int]] = {}
    # (abstractNumId, ilvl) → 그 수준을 마지막으로 올린 값. **형제의 창**이다
    # — 카운터는 `numId` 마다 두고, 자기 `numId` 가 그 수준을 아직 올리지
    # 않았을 때만 여기를 본다
    recent: Dict[Tuple[str, int], int] = {}
    # abstractNumId → 그것을 가리키는 numId 들. **선언 순서**라 결정적이다
    family: Dict[str, List[str]] = {}
    for one in doc.numbering_defs:
        if one.abstract:
            family.setdefault(one.abstract, []).append(one.num_id)
    found = []
    for site in sites:
        got = effective(site.para)
        if got is None:
            continue
        num_id, ilvl, source = got
        if num_id in ("", "0"):
            continue                      # 상속된 번호를 끈 선언
        one = defs.get(num_id)
        if one is None:
            continue
        levels = {lvl.ilvl: lvl for lvl in one.levels}
        here = levels.get(ilvl)
        if here is None:
            continue

        # **번호는 글자에 붙는다.** 글자가 없는 문단은 번호를 받지 않으므로
        # 카운터를 올리지도, 깊은 수준을 다시 시작시키지도 않는다 — 셈은
        # 번호를 받은 문단만 센다. "글자가 없다" 는 **런 글자를 이어 붙인
        # 평문에 공백 아닌 글자가 하나도 없는 것**이다
        if not site.para.text.strip():
            continue

        seats = counter.setdefault(num_id, {})
        start = here.start if here.start is not None else 1
        seats[ilvl] = seats.get(ilvl, start - 1) + 1
        if one.abstract:
            recent[(one.abstract, ilvl)] = seats[ilvl]
        # **깊은 수준을 다시 시작한다.** `lvlRestart = 0` 이면 두고,
        # 값이 있으면 그 수준보다 얕은 것이 나왔을 때만 다시 시작한다
        for deep, lvl in levels.items():
            if deep <= ilvl:
                continue
            if lvl.restart == 0:
                continue
            if lvl.restart is not None and ilvl + 1 < lvl.restart:
                continue
            seats.pop(deep, None)
            if not one.abstract:
                continue
            # **형제도 함께 다시 시작한다.** 얕은 수준이 올라갔으면 그
            # 추상 정의의 깊은 수준은 전부 처음부터다 — 한쪽만 지우면
            # 형제가 장을 넘어 번호를 이어 간다
            recent.pop((one.abstract, deep), None)
            for other in family.get(one.abstract, ()):
                kin = counter.get(other)
                if kin is not None:
                    kin.pop(deep, None)

        if here.fmt == BULLET:
            text = here.text
            unknown = False
        elif here.fmt == NO_TEXT or not here.text:
            text, unknown = "", False
        else:
            unknown = False
            out = []
            last = 0
            for mark in _PLACE.finditer(here.text):
                out.append(here.text[last:mark.start()])
                want = int(mark.group(1)) - 1
                lvl = levels.get(want)
                value = seats.get(want)
                if value is None and lvl is not None:
                    # 자기 `numId` 가 그 수준을 올린 적이 없는데 **자기
                    # 선언**이 있으면 그것을 쓴다. `w:startOverride` 는
                    # "이 실례의 그 수준은 이 값에서 시작한다" 고 적힌
                    # 사실이고 추측이 아니다 (D-101) — 형제가 올려 둔 값은
                    # 다른 실례의 사실이므로 **자기 선언이 이긴다**
                    value = lvl.start_override
                if value is None and one.abstract:
                    # 자기 `numId` 가 그 수준을 올린 적이 없다. 같은
                    # `w:abstractNum` 을 가리키는 **형제**가 올려 둔 값이
                    # 있으면 그것이 선언된 사실이고, `w:start` 로 채우는
                    # 것은 추측이다
                    value = recent.get((one.abstract, want))
                if value is None:
                    value = (lvl.start if lvl is not None
                             and lvl.start is not None else 1)
                fmt = "decimal" if here.legal else (lvl.fmt if lvl else "")
                piece, bad = render(value, fmt)
                unknown = unknown or bad
                out.append(piece)
                last = mark.end()
            out.append(here.text[last:])
            text = "".join(out)

        depth = len(_PLACE.findall(here.text)) or (ilvl + 1)
        found.append(NumberLabel(path=site.path, text=text, depth=depth,
                                 source=source, num_id=num_id, ilvl=ilvl,
                                 fmt=here.fmt, unknown_fmt=unknown))
    return tuple(found)
