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

글자가 없는 문단은 번호를 받지 않는다 — 라벨을 내지 않는다 (D-116).
"글자가 없다" 는 런 글자를 이어 붙인 평문에 **공백 아닌 글자가 하나도
없는 것**이다. **수식은 글자다** — 수식(`ir0.Math` 인라인)이 든 문단은 런
글자가 없어도 글자 있는 문단으로 센다 (F-128).

## 글자 없는 번호 문단도 **센다** (D-163)

라벨을 받지 않아도 그 문단은 번호 문단과 똑같이 센다 — 그 수준의
카운터를 올리고, 깊은 수준을 다시 시작시키고, 건너뛴 얕은 수준을 적는다.
**표 안팎을 가르지 않는다.** 근거는 **Word 가 찍은 번호**다 — 그냥 빈
문단 · 쪽 나눔만 · 책갈피만 · 공백만 · 탭만 든 문단 · 스타일 번호의 빈
문단 · 표 칸 안의 빈 문단 뒤 항목에 Word 는 그 문단을 센 번호를 찍는다
(`05_external/results/Q148_word_probe.txt` §3 · `Q150_word_probe.txt`
H02 · H03).

세지 않는 글자 없는 번호 문단은 **둘**이다 (`_uncounted`). 둘 다 같은
탐침에서 Word 가 세지 않았다.

- **구역 나눔(`w:pPr/w:sectPr`)을 든 문단** — 번호가 문단 직접이든
  스타일에서 왔든 같다
- **문단표가 숨김(`w:pPr/w:rPr/w:vanish`)인 문단** — 문단의 **직접
  선언만** 읽는다. 스타일 사슬이 건 숨김은 IR₀ 에 실려 있지 않다

글자 있는 문단은 이 둘이어도 보통대로 센다 — Word 가 글자 있는 구역 나눔
문단에 보통대로 번호를 찍었다 (같은 탐침 §3).

문단표가 삭제로 표시된(`w:pPr/w:rPr/w:del`) 글자 없는 문단도 세지 않는다.
이것은 번호 규칙이 아니라 변경 추적을 읽는 규칙의 따름이다 — 모든 변경을
수락한 최종본으로 읽으므로 (D-81), 글자 없이 문단표마저 지워진 문단은 그
최종본에 없다.

전에는 표 밖의 글자 없는 번호 문단을 모두 세지 않았다 (D-102). 그 근거인
`TOC` 결과 캐시 문서의 표 밖 빈 번호 문단은 모두 구역 나눔 문단이었고,
D-163 이 D-102 의 조건을 그 갈래로 좁혔다. 표 칸 안만 따로 세던 갈림
(D-106)은 이 규칙에 들어왔다 — 같은 규칙이 표 칸 안에서도 센다.

이것은 DLA 자신의 정책이고 "뒤 단계가 그 문단을 버릴 것이기 때문" 이
아니다 — 뒤 단계의 판단을 여기서 되풀이하면 패스의 책임이 섞인다
(`AGENTS.md` §4). 이 규칙을 지키는 검사는 `04_check/numcount.py` 증인
⑦ · ⑧ · ⑩ · ⑫ · ⑮ 이고 기댓값의 근거를 그 머리말이 가진다.

## 카운터

수준마다 카운터를 둔다. 어떤 수준이 나오면 **그보다 깊은 수준은 다시
시작한다.** `w:lvlRestart` 가 있으면 그 지정을 따른다 — 값이 0 이면
다시 시작하지 않는다.

**카운터는 `abstractNumId` 마다 둔다 — 형제 `numId` 는 카운터를
공유한다** (D-105). ECMA-376 에서 `w:num` 하나는 목록의 **실례**이지만,
같은 `w:abstractNum` 을 가리키는 실례들은 한 목록의 **이어지는 번호**로
매겨진다. 추상 정의가 없는 `w:num` 은 이을 형제가 없으므로 **자기 혼자
쓰는 자리**다. 이것이 D-76 의 "카운터는 `numId` 마다" 를 뒤집는다 —
뒤집은 근거는 `DECISIONS.md` D-105 가 가진다.

**자기 선언은 그 공유 카운터를 다시 시작시킨다.** `w:startOverride` 는
"이 실례의 그 수준은 이 값에서 시작한다" 고 **적힌 사실**이므로 이어짐보다
세다. 두 조각은 **한 쌍으로만 뜻을 갖는다** — 공유만 두면 다시 시작해야 할
실례가 형제의 번호를 이어 간다.

**선언은 그 실례(`w:num`)를 처음 쓰는 문단에서 쓰이고 거기서 끝난다**
(F-58). 그 문단이 쓰는 수준에 선언이 있으면 공유 카운터의 그 수준을 버리고
그 값에서 다시 센다. **그 뒤의 문단에서는 어느 수준의 선언도 다시 쓰이지
않는다** — 선언은 **수준마다 따로** 쓰이지 않는다. 수준마다 쓰면, 한
실례가 뒤에 처음 쓰는 수준마다 선언이 되살아나 **형제가 그 사이에 올려 둔
공유 카운터를 버린다**.

그 자리의 근거는 **문서 자신의 `TOC` 결과 캐시**다 — Word 가 그린 목차
줄이 그 제목의 번호를 글자로 들고 있고, 그 글자가 "선언은 뒤 문단에서 다시
쓰이지 않는다" 쪽이다 (Q-74 · Q-75 측정 기록).

**함께 재고 기각한 둘째 읽기** — "실례를 시작할 때 **선언된 모든 수준**의
override 를 그 자리에서 함께 적용한다". 이 읽기는 실례가 **쓰지도 않는
수준**의 선언까지 적용하므로, 깊은 수준에만 쓰이는 실례 하나가 형제가 올려
둔 **얕은 수준의 공유 카운터를 지운다**. 그 자리의 `TOC` 결과 캐시는 얕은
수준이 **이어졌다**고 글자로 말한다 — 그래서 기각했다 (Q-75). 두 읽기가
갈리는 자리와 그 자리의 캐시 값은 Q-75 측정 기록이 기준 커밋과 함께 가진다.

깊은 수준의 재시작도 같은 공유 자리에서 일어난다. 얕은 수준이 올라갔으면
그 추상 정의의 깊은 수준은 전부 처음부터다. 형제가 올려 둔 값을 잇는 것과
깊은 수준의 재시작은 Word 정답으로 확인했다 (`04_check/numcount.py`
증인 ①·④). `w:startOverride` 를 선언한 `numId` 는 형제가 올려 둔 값을
**잇지 않는다** — 위의 다시 시작 규칙이 그 선언을 지킨다 (증인 ③).

**건너뛴 수준은 시작값으로 센다** (D-162). 깊은 수준의 문단이 먼저 나오면
그보다 얕은 수준 가운데 **지금 값이 없는** 수준 — 한 번도 쓰이지 않았거나
마지막으로 다시 시작한 뒤 쓰이지 않은 수준 — 은 건너뛴 것이다. 그 수준의
시작값(`w:start`, 없으면 1)을 카운터에 **적는다** — 보여 주기만 하지
않는다. 그래서 뒤에 그 수준의 문단이 오면 시작값 + 1 이다. 세는 것은
**수준**이고 `lvlText` 의 `%n` 이 아니다 — 깊은 수준의 `lvlText` 가 그
수준을 가리키지 않아도 적는다. 근거는 **Word 가 찍은 번호**다 (F-135 ·
`04_check/numcount.py` 증인 ⑭). 전에는 이 자리를 보여 주기만 했다 — 그때
가진 오라클(`TOC` 결과 캐시)이 가르지 못하던 자리다 (D-103).

**그래도 `%n` 이 가리키는 수준의 카운터가 비어 있을 수 있다** — 자기보다
**깊은** 수준이나 정의에 **없는** 수준을 가리킬 때다. 그때 채울 값의 차례는
둘이고, 앞의 것이 이긴다.

| | 쓰는 값 | 무엇인가 |
|---|---|---|
| ① | 공유 카운터 | 그 추상 정의의 그 수준이 **실제로 닿은 값** |
| ② | `w:start` 또는 1 | **추측** — 보여 주기만 하고 카운터에 적지 않는다 |

**사이에 있던 두 단계를 지웠다** (F-55 · 사용자 지시 2026-12-06). 공유
카운터 아래에서 닿지 않는 자리였다.

- 자기 `w:startOverride` (D-103) — 그 선언이 있는 수준의 `start` 는 **그
  선언의 실효값**이다 (D-101). 그러므로 그 단계가 내는 수는 ② 가 내는 수와
  **같았다**
- 형제의 창 (D-76) — 형제가 올려 둔 값을 따로 들던 사전이다. 공유 카운터와
  **같은 때 채워지고 같은 때 지워졌으므로** ① 이 비어 있으면 그것도 비어
  있었다

## 카운터의 자리는 **이야기**마다다 (D-165)

카운터의 자리에 **이야기**를 더한다 — 본문 흐름(표 칸 · `w:sdt` 포함)
하나, 글상자 전체 하나. 글상자 안의 번호 문단은 본문의 카운터를 올리지
않고 본문의 문단도 글상자의 카운터를 올리지 않는다. **글상자끼리는 문서
순서로 이어 센다** — 상자마다 따로 세지 않는다. 근거는 **Word 가 찍은
번호**다 (`05_external/results/Q148_word_probe.txt` §2 · F-138 ·
`04_check/numcount.py` 증인 ⑱). 전에는 한 줄로 셌다 — 상자의 블록이 닻
문단 바로 뒤에 펼쳐지므로 (D-53) 그 뒤 본문의 번호가 상자의 번호 문단만큼
밀렸다.

이야기 안에서는 위의 규칙이 그대로다 — 형제 `numId` 의 공유(D-105) ·
선언의 한 번 쓰임(F-58) · 건너뛴 수준(D-162) · 글자 없는 문단(D-163).
이야기는 따로 센 문서와 같으므로 선언도 **이야기마다** 그 실례를 처음 쓰는
문단에서 쓰인다 — 이 갈래는 Word 로 읽지 않았다.

글상자 안인지는 IR₀ 가 적은 **출처**로 가른다 (`origin` — D-53 · D-138).
상자에서 펼친 표는 표 블록에만 출처가 적히므로 그 칸 안의 문단은 그 표의
경로 아래에 있는지로 가른다. 블록 `w:sdt` 에는 출처가 적히지 않으므로 상자
안 블록 `w:sdt` 의 문단은 가르지 못하고 본문 흐름으로 센다 — 출처를 적으려면
IR₀ 스키마를 바꿔야 한다 (`AGENTS.md` §4).

**파트(머리말 · 꼬리말 · 각주 · 미주 · 메모)는 가르지 않는다** — 그 안의
번호는 Word 로 재지 않았다 (D-165 "모르는 것"). 파트의 문단은 상자 안이든
밖이든 본문 흐름의 카운터를 잇는다.

## `lvlText` 의 `%n`

`%n` 은 **n 번째 수준**(1 부터)의 현재 카운터를 그 수준의 `numFmt` 로
쓴 값이다. `w:isLgl` 이 켜져 있으면 전부 십진수로 쓴다.

**`numFmt` 가 `none` 인 수준의 `%n` 은 빈 글자다** (D-164). `lvlText` 의
나머지 글자는 그대로 남는다 — 수준 0 이 `none` 이면 `%1.%2.` 는 `.1.` 이다.
그 수준의 카운터는 보통대로 센다 — 글자가 없을 뿐 그 수준의 문단도 깊은
수준을 다시 시작시킨다. 근거는 **Word 가 찍은 번호**다 (F-136 ·
`04_check/numcount.py` 증인 ⑰). 전에는 모르는 꼴로 보고 십진수로 썼다.

## 꼴 다섯의 글자 (F-137)

- `koreanDigital` — 수를 **한 자리씩** 한글 숫자로 쓴다. 숫자 0 은 `영`
  이다 — 10 은 `일영`, 101 은 `일영일`
- `ganada` · `chosung` — 차례의 열네 글자를 **돈다** — 15 는 다시 `가` · `ㄱ`
- `upperLetter` · `lowerLetter` — 글자 하나를 **겹친다** — 27 은 `AA`, 28 은
  `BB`, 53 은 `AAA`. 겹치는 횟수도 돈다 (`_repeated`)

근거는 **Word 가 찍은 글자**다 (`05_external/results/Q160_word_formats.txt` ·
`04_check/numcount.py` 증인 ⑳). 전에는 `koreanDigital` 을 모르는 꼴로 보고
십진수로 썼고, 나머지 넷은 차례가 끝나면 자리를 늘려 썼다(`가가` · `AB`).
0 이하의 값은 Word 로 읽지 않았다 — 영문자 · 한글 차례 꼴은 전처럼 빈 글자이고,
`koreanDigital` 은 0 이면 숫자 0 의 글자 `영` · 음수면 아래의 모르는 꼴 길이다.

## 모르는 `numFmt`

십진수로 쓰고 **그 수를 라벨에 적는다**. 조용히 틀리지 않게 한다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional, Tuple

from .. import ir0
from . import walk
from .walk import Site

_PLACE = re.compile(r"%(\d)")

# 카운터를 두는 자리의 앞머리. 공유하는 자리와 혼자 쓰는 자리가 한 사전에
# 들어가므로, `abstractNumId` 와 `numId` 가 서로 다른 이름 공간임을 앞머리로
# 가른다 (D-105)
_SHARED = "abstract"
_ALONE = "num"

# 카운터의 **이야기** (D-165). 본문 흐름과 글상자 전체가 저마다 카운터를
# 둔다 — 글상자끼리는 한 이야기다
_FLOW = "flow"
_BOX = "box"

# 글자가 없는 번호. `w:numFmt` 가 `none` 이면 자리만 있고 글자가 없다
NO_TEXT = "none"
BULLET = "bullet"

# 한글 번호. **명세가 정한 차례이고 낱말 목록이 아니다** —
# `ganada` 는 한글 자모 차례, `chosung` 은 초성 차례다
_GANADA = "가나다라마바사아자차카타파하"
_CHOSUNG = "ㄱㄴㄷㄹㅁㅂㅅㅇㅈㅊㅋㅌㅍㅎ"
# `koreanDigital` — 숫자 0 부터 9 까지 한 자리의 글자
_KOREAN_DIGITS = "영일이삼사오육칠팔구"
# 영문자 번호가 글자를 겹치는 횟수는 이 수를 돈다 (F-137 — Word 가 찍은 글자)
_LETTER_TURN = 30
# `decimalEnclosedCircle` — ①②③… 는 유니코드가 20개까지만 준다
_CIRCLED = "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
_ROMAN = ((1000, "m"), (900, "cm"), (500, "d"), (400, "cd"), (100, "c"),
          (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"),
          (5, "v"), (4, "iv"), (1, "i"))
# 켜고 끄는 속성의 끔 (ECMA-376 `ST_OnOff`)
_OFF = ("0", "false", "off")

# 이 규칙이 **어느 픽스처를 보고 만들어졌는가.** `captions.TUNED_ON` 과 같은
# 뜻이고 `04_check/labels.py` 가 `dla/` 의 것을 모아 낸다.
TUNED_ON = {
    # 인라인 수식 하나뿐인 번호 문단 — 수식은 글자다 (F-128)
    "math_is_text": ("수식혼합_시험문서 body[42]",),
    # 건너뛴 수준은 시작값으로 센다 (D-162 · F-135)
    "skipped_level": ("자동번호_시험문서 body[34]",
                      "자동번호_시험문서 body[60]",
                      "자동번호_시험문서 body[146]",
                      "자동번호_시험문서 body[147]",
                      "자동번호_시험문서 body[148]",
                      "자동번호_시험문서 body[149]",
                      "자동번호_시험문서 body[247]"),
    # 글자 없는 번호 문단도 센다 — 빈 문단 · 탭만 든 문단 (D-163 · F-140)
    "blank_counts": ("자동번호_시험문서 body[178]",
                     "자동번호_시험문서 body[180]"),
    # 문단표가 삭제로 표시된 글자 없는 문단은 세지 않는다 (D-81 의 따름)
    "deleted_mark": ("자동번호_시험문서 body[174]",),
    # 번호 없음(`none`) 수준의 `%n` 은 빈 글자다 (D-164 · F-136)
    "none_level": ("자동번호_시험문서 body[259]",
                   "자동번호_시험문서 body[261]",
                   "자동번호_시험문서 body[263]"),
    # 글상자의 번호는 본문과 따로 센다 — 글상자끼리는 잇는다 (D-165 · F-138)
    "box_story": ("자동번호_시험문서 body[165]",
                  "자동번호_시험문서 body[166]",
                  "자동번호_시험문서 body[167]",
                  "자동번호_시험문서 body[168]"),
    # `koreanDigital` 은 수를 한 자리씩 한글 숫자로 쓴다 (F-137)
    "korean_digital": ("자동번호_시험문서 body[55]",),
}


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


def _cycled(value: int, alphabet: str) -> str:
    """차례를 **돈다** — 1 → 가 · 14 → 하 · 15 → 가 (F-137)."""
    if value <= 0:
        return ""
    return alphabet[(value - 1) % len(alphabet)]


def _repeated(value: int, alphabet: str) -> str:
    """글자 하나를 **겹친다** — 1 → a · 26 → z · 27 → aa · 28 → bb · 53 → aaa.

    글자는 `(v−1) mod 26` 번째이고 `((v−1) // 26) mod 30 + 1` 번 쓴다 —
    겹치는 횟수도 돈다 (F-137).
    """
    if value <= 0:
        return ""
    times, rest = divmod(value - 1, len(alphabet))
    return alphabet[rest] * (times % _LETTER_TURN + 1)


def _digits(value: int) -> str:
    """수를 **한 자리씩** 한글 숫자로 — 10 → 일영 · 101 → 일영일 (F-137)."""
    return "".join(_KOREAN_DIGITS[int(one)] for one in str(value))


def render(value: int, fmt: str) -> Tuple[str, bool]:
    """카운터 하나를 글자로. `(글자, 모르는 꼴인가)`.

    `none` 은 빈 글자다 — 자리만 있고 글자가 없다 (D-164).
    """
    if fmt == NO_TEXT:
        return "", False
    if fmt in ("decimal", "", "decimalFullWidth", "decimalHalfWidth"):
        return str(value), False
    if fmt == "decimalZero":
        return "%02d" % value, False
    if fmt == "lowerLetter":
        return _repeated(value, "abcdefghijklmnopqrstuvwxyz"), False
    if fmt == "upperLetter":
        return _repeated(value, "ABCDEFGHIJKLMNOPQRSTUVWXYZ"), False
    if fmt == "lowerRoman":
        return _roman(value), False
    if fmt == "upperRoman":
        return _roman(value).upper(), False
    if fmt == "ganada":
        return _cycled(value, _GANADA), False
    if fmt == "chosung":
        return _cycled(value, _CHOSUNG), False
    if fmt == "koreanDigital" and value >= 0:
        return _digits(value), False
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


def _uncounted(para: ir0.Paragraph) -> bool:
    """글자 없는 번호 문단 가운데 **세지 않는** 것인가 (D-163).

    구역 나눔(`w:pPr/w:sectPr`)을 들었거나 문단표가 숨김
    (`w:pPr/w:rPr/w:vanish`)이다 — 둘 다 Word 가 세지 않았다. 숨김은 문단의
    직접 선언만 읽는다. 스타일 사슬이 건 숨김은 IR₀ 에 실려 있지 않다.

    문단표가 삭제로 표시된(`w:pPr/w:rPr/w:del`) 문단도 세지 않는다 — 변경
    추적은 모든 변경을 수락한 최종본으로 읽고 (D-81), 글자 없이 문단표마저
    지워진 문단은 그 최종본에 없다.
    """
    if "pPr/sectPr" in para.props:
        return True
    if "pPr/rPr/del" in para.props:
        return True
    hidden = para.props.get("pPr/rPr/vanish")
    return hidden is not None and hidden.val not in _OFF


def _defs(doc: ir0.Document):
    return {one.num_id: one for one in doc.numbering_defs}


def _seat(one: ir0.NumDef, num_id: str) -> Tuple[str, str]:
    """카운터를 두는 자리 — **`abstractNumId` 마다 하나**다 (D-105).

    같은 `w:abstractNum` 을 가리키는 `w:num` 들은 한 목록의 이어지는 번호로
    매겨지므로 카운터를 **공유한다**. 추상 정의가 없는 `w:num` 은 이을
    형제가 없으므로 자기 혼자 쓴다.
    """
    if one.abstract:
        return (_SHARED, one.abstract)
    return (_ALONE, num_id)


def _boxed(doc: ir0.Document) -> frozenset:
    """본문에서 **글상자 안**인 문단의 경로 (D-165).

    상자에서 펼친 블록은 `origin` 이 `"textbox"` 다 (D-53 · D-138). 표는 표
    블록에만 적히므로 그 칸 안의 문단은 그 표의 경로 아래에 있는지로 가른다.
    파트는 보지 않는다 — 파트의 번호는 Word 로 재지 않았다.
    """
    tables = tuple(one.path + ".r" for one in walk.tables(doc)
                   if one.table.origin == "textbox")
    return frozenset(site.path for site in walk.paragraphs(doc)
                     if site.para.origin == "textbox"
                     or site.path.startswith(tables))


def label(doc: ir0.Document,
          sites: Tuple[Site, ...]) -> Tuple[NumberLabel, ...]:
    """번호 라벨을 문서 순서로 낸다. **출력을 바꾸지 않는다.**"""
    defs = _defs(doc)
    # 글상자 안 문단 — 카운터의 이야기를 가른다 (D-165)
    boxed = _boxed(doc)
    # 카운터를 두는 자리(이야기 + `_seat`) → ilvl → 카운터. 형제 `numId` 는
    # **한 이야기 안에서 한 자리를 공유한다** (D-105 · D-165)
    counter: Dict[Tuple[str, str, str], Dict[int, int]] = {}
    # 이미 쓴 실례(이야기, `numId`) — 선언이 있든 없든 그 이야기에서 그
    # 실례를 쓴 문단이 하나라도 지나갔으면 든다. 선언은 그 **실례를 처음 쓰는
    # 문단에서** 한 번 쓰이고 거기서 끝난다 (F-58) — 수준마다 따로 쓰이지
    # 않는다. 이야기마다 따로 센다 (D-165). **순회하지
    # 않는다** — 들었는지만 묻는다 (`AGENTS.md` §2-3: `set` 순회를 출력
    # 순서에 쓰지 않는다)
    used = set()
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

        # **번호는 글자에 붙는다.** 글자가 없는 문단은 번호를 받지 않는다
        # (D-116) — "글자가 없다" 는 **런 글자를 이어 붙인 평문에 공백 아닌
        # 글자가 하나도 없는 것**이다. **수식은 글자다** — `ir0.Math`
        # 인라인이 든 문단은 글자 있는 문단이다 (F-128)
        #
        # 그래도 **센다** (D-163) — 카운터를 올리고 깊은 수준을 다시
        # 시작시키고 건너뛴 얕은 수준을 적은 뒤 라벨만 끊는다. 표 안팎을
        # 가르지 않는다. 세지 않는 문단은 `_uncounted` 가 가른다
        blank = False
        has_math = any(isinstance(item, ir0.Math)
                       for item in site.para.inlines)
        if not site.para.text.strip() and not has_math:
            if _uncounted(site.para):
                continue
            blank = True

        # **이야기마다 따로 센다** (D-165) — 글상자 안의 문단은 본문의
        # 카운터를 올리지 않고 글상자끼리는 한 자리를 잇는다
        story = _BOX if site.path in boxed else _FLOW
        seats = counter.setdefault((story,) + _seat(one, num_id), {})
        # **자기 선언이 공유 카운터를 다시 시작시킨다** (D-105). 선언은
        # "이 실례의 그 수준은 이 값에서 시작한다" 는 사실이고, **그 실례를
        # 처음 쓰는 문단에서** 쓰이고 거기서 끝난다 (F-58). 그 문단이 쓰는
        # 수준에 선언이 있으면 형제가 올려 둔 값을 버리고 그 값에서 다시
        # 센다. 뒤 문단에서는 **어느 수준의 선언도 다시 쓰이지 않는다**
        if here.start_override is not None and (story, num_id) not in used:
            seats.pop(ilvl, None)
        used.add((story, num_id))
        start = here.start if here.start is not None else 1
        seats[ilvl] = seats.get(ilvl, start - 1) + 1
        # **깊은 수준을 다시 시작한다.** `lvlRestart = 0` 이면 두고, 값 n
        # 이면 **`ilvl` 이 n−1 이하인 수준**(1 부터 센 n 수준 이하)이
        # 쓰였을 때만 다시 시작한다 — 쓰인 수준이 그보다 깊으면 둔다.
        # 선언이 없으면 자기보다 얕은 수준이 쓰일 때마다 다시 시작한다.
        # 근거는 ECMA-376 `w:lvlRestart` 와 **Word 가 찍은 번호**다 (F-153 ·
        # `04_check/numcount.py` 증인 ⑲)
        for deep, lvl in levels.items():
            if deep <= ilvl:
                continue
            if lvl.restart == 0:
                continue
            if lvl.restart is not None and ilvl + 1 > lvl.restart:
                continue
            # **형제도 함께 다시 시작한다.** 얕은 수준이 올라갔으면 그
            # 추상 정의의 깊은 수준은 전부 처음부터다 — 자리를 공유하므로
            # 이 한 줄이 형제까지 지운다
            seats.pop(deep, None)
            if not one.abstract:
                continue
            for other in family.get(one.abstract, ()):
                kin = counter.get(other)
                if kin is not None:
                    kin.pop(deep, None)

        # **건너뛴 얕은 수준을 시작값으로 센다** (D-162). 이 문단보다 얕은
        # 수준에 **지금 값이 없으면** — 한 번도 쓰이지 않았거나 마지막으로
        # 다시 시작한 뒤 쓰이지 않았다 — 그 수준의 시작값을 카운터에
        # **적는다.** 보여 주기만 하면 뒤에 오는 그 수준의 문단이 다시
        # 시작값을 받는데, Word 는 거기에 시작값 + 1 을 찍는다 (F-135).
        # 적는 것은 정의에 있는 **얕은 수준 전부**다 — `lvlText` 의 `%n` 이
        # 가리키는 수준만이 아니다. 글자 없는 문단도 번호 문단과 똑같이
        # 세므로 (D-163) 이 셈에 든다
        for shallow, lvl in levels.items():
            if shallow < ilvl and shallow not in seats:
                seats[shallow] = lvl.start if lvl.start is not None else 1

        # 글자 없는 문단은 **라벨을 받지 않는다** — 셈만 하고 끊는다
        # (D-116 · D-163)
        if blank:
            continue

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
