# -*- coding: utf-8 -*-
"""DB — 문단의 블록 종류. **모든 문단이 태그를 정확히 하나 받는다.**

## 태그는 IR₀ 의 선언을 범주화한 것이다

정답지도 정책도 보지 않는다. 묻는 것은 **"IR₀ 가 이 문단에 대해 무엇을
선언했는가"** 하나다. 그래서 추론이 없고 임계값이 없고 채점할 오라클도 필요
없다 — 선언을 옮긴 것이므로 틀릴 자리가 없다.

반대로 **하지 않는 것**을 분명히 적는다.

## D8a 가 다루지 않는 것 — 구분선

명세 §3 의 `Artifact` 는 `empty`·`page_break`·`separator` 셋을 갈래로 둔다.
**`separator` 는 넣지 않는다 — 선언이 없다.**

    pPr/pBdr        1 건. 그런데 `L1_naive` 머리말의 **밑줄**이고 글자가 있다.
                    구분선이 아니다
    divider.png     1 건. 300×8 px — 가로세로 비로 판별해야 하므로 **추론**이다

둘 다 D8b(추론) 소관이다. 지지 픽스처가 각 1 건이기도 하다.

    들여쓰기 → 인용        `ind` 는 선언이지만 "인용" 은 판단이다. 정규화 소관
    번호 붙은 수식 → 블록   선언은 인라인(`oMath`)이다. 블록으로 낼지는 출력 정책
    빈 문단 → 제거         태그는 `empty` 까지다. 지우는 것은 정규화 소관
    캡션 패턴 → 캡션        글자를 읽는 것은 추론이다. 선언된 캡션은 D7a 가 한다

이 패스가 하는 일은 **"태그 없음" 을 결함으로 만드는 것**이다. 그 전에는
문단의 69% 가 태그 없음이어서 결함과 "아직 안 한 것" 을 구별할 수단이 없었다.

## 우선순위 — OOXML 의 구체성 순서

한 문단이 여러 선언을 가질 수 있으므로 순서가 필요하다. 더 구체적인 선언이
이긴다 — 문단 수준 선언이 인라인 구성보다 구체적이고, 인라인 중에서는 울타리를
가진 것(`oMathPara`)이 그렇지 않은 것보다 구체적이다.

    1. pPr/numPr        문단이 목록 소속을 선언          list
    2. Math.display     `m:oMathPara` 울타리 선언        math
    3. Chart            인라인 타입                     chart
    4. Drawing          인라인 타입                     figure
    5. Break(page) 뿐    인라인 타입                     artifact/page_break
    6. 인라인 없음        구조                          artifact/empty
    7. 그 외             선언 없음 → 본문 문단            text

## 라벨이 함께 싣는 것

`kind` 하나로는 Materialize 가 판단할 수 없는 사실이 둘 있다.

    with_text   글자가 함께 있는가. `RQ` 로 치면 떠 있는 그림을 들어낼지의 근거
    anchored    `wp:anchor` 선언. 글 흐름 **밖**이라는 뜻이다
    level       목록 깊이(`w:ilvl`). 중첩 목록의 들여쓰기 근거
    num_id      `w:numId`. **목록의 경계**다 — 바뀌면 다른 목록이고, 같으면
                `ilvl` 이 달라도 같은 목록 안의 중첩이다

셋 다 **선언 또는 구성**이고 판단이 아니다. 들어낼지 말지는 Materialize 가
정한다.

`kind` 가 하나여도 정보를 잃지 않는다 — 글자가 함께 있는지는 `with_text` 에
남는다. `RQ-NM-16`(떠 있는 이미지 들어내기) 같은 뒤 단계가 그것을 읽는다.

## 스타일이 말하는 역할은 여기서 보지 않는다

`style.key` 가 `caption`·`quote`·`heading N` 을 선언하는 문단은 D3·D7a 가 이미
태그한다. 이 패스는 `taken` 으로 그 자리를 건너뛴다 — 두 번 태그하면 불변식
("정확히 하나")이 깨진다.
"""

from __future__ import annotations

import dataclasses
from typing import Mapping, Optional, Tuple

from .. import ir0
from .walk import Site


# 그림 요소. `tables.py` 의 `_PICTURES` 와 같은 이유로 `Chart` 를 포함한다 —
# 담는 자리를 바꾸면 읽는 자리도 따라가야 한다.
_PICTURES = (ir0.Drawing, ir0.Chart)


@dataclasses.dataclass(frozen=True)
class BlockLabel:
    """문단 하나의 블록 종류. 전부 IR₀ 선언에서 온다."""

    path: str
    kind: str              # list | math | chart | figure | artifact | text
    detail: str = ""       # 종류 안의 갈래. list 의 bullet/ordered 등
    with_text: bool = False  # 글자가 함께 있는가 — 선언이 아니라 구성
    anchored: bool = False   # `wp:anchor` 로 선언된 그림·차트를 담았는가
    level: int = 0           # 목록 깊이 (`w:ilvl`). 목록이 아니면 0
    num_id: str = ""         # `w:numId`. 목록의 **경계**를 가른다
    lvl_text: str = ""       # `numbering.xml` 의 `w:lvlText`. 참조용
    evidence: str = ""     # 어느 선언에서 왔는가


def _text(para: ir0.Paragraph) -> bool:
    return bool(para.text.strip())


def _first(para: ir0.Paragraph, kind):
    for item in para.inlines:
        if isinstance(item, kind):
            return item
    return None


def _only_page_break(para: ir0.Paragraph) -> bool:
    """글자 없는 런을 뺀 나머지가 쪽 나눔뿐인가."""
    items = [i for i in para.inlines
             if not (isinstance(i, ir0.Run) and not i.text.strip())]
    return bool(items) and all(isinstance(i, ir0.Break) and i.kind == "page"
                               for i in items)


def classify(site: Site) -> BlockLabel:
    """문단 하나를 태그한다. IR₀ 선언만 본다."""
    para = site.para
    text = _text(para)

    anchored = any(isinstance(i, _PICTURES) and i.anchored
                   for i in para.inlines)

    def made(kind, detail="", why="", level=0, num_id="", lvl_text=""):
        return BlockLabel(path=site.path, kind=kind, detail=detail,
                          with_text=text, anchored=anchored, level=level,
                          num_id=num_id, lvl_text=lvl_text, evidence=why)

    num = para.numbering
    if num is not None and num.num_id != "0":
        # `numId=0` 은 OOXML 에서 "목록에서 제거" 다. 빼지 않으면 목록이 아닌
        # 문단이 목록이 된다.
        return made("list", "bullet" if num.fmt == "bullet" else "ordered",
                    "pPr/numPr numId=%s ilvl=%d numFmt=%s"
                    % (num.num_id, num.level, num.fmt or "?"),
                    level=num.level, num_id=num.num_id,
                    lvl_text=num.lvl_text)

    if any(isinstance(i, ir0.Math) and i.display for i in para.inlines):
        return made("math", "display", "m:oMathPara")
    if _first(para, ir0.Math) is not None:
        return made("math", "inline", "m:oMath")

    if _first(para, ir0.Chart) is not None:
        return made("chart", "", "c:chart")
    if _first(para, ir0.Drawing) is not None:
        return made("figure", "", "w:drawing")

    # D8a — 잡음 표지. **표시만 하고 남긴다** (명세 §3 `Artifact`).
    # 지우는 것은 정규화 소관이고, 여기서 지우면 I1(텍스트 보존)이 깨진다.
    if _only_page_break(para):
        return made("artifact", "page_break", 'w:br type="page"')

    if not para.inlines:
        return made("artifact", "empty", "인라인 없음")

    return made("text", "", "선언 없음")


def label(sites: Tuple[Site, ...],
          taken: Optional[Mapping[str, str]] = None) -> Tuple[BlockLabel, ...]:
    """다른 패스가 태그하지 않은 문단을 전부 태그한다."""
    skip = taken or {}
    return tuple(classify(site) for site in sites if site.path not in skip)
