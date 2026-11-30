# -*- coding: utf-8 -*-
"""DQ — 인용 문단. **선언 하나와 문서 내 서열 하나.**

명세: `02_docs/13_indent_quote.md` 의 측정이 근거다.

```text
style.key == 'quote'              선언        provenance = style
왼쪽 들여쓰기 > 본문 최빈값          문서 내 서열  provenance = heuristic
```

## 근거가 둘인 이유

정답지의 인용 3 건이 **서로 다른 근거**를 가진다. 하나만 보면 놓친다.

```text
L1_spec02 body[7]    ind left=800   style=''        들여쓰기
L1_spec02 body[46]   ind 없음        style='quote'   **선언**
L1_naive  body[62]   ind left=504   style=''        들여쓰기
```

실측: 일치 3 · 누락 0 · 초과 0.

## 임계값이 아니다

최빈값은 **그 문서가 스스로 말한 기준선**이다. 바깥에서 가져온 수가 아니고,
`stats.py` 의 `size_tiers`·`space_tiers` 와 같은 종류다.

열 문서 179 문단 중 들여쓰기가 0 이 아닌 것이 **2 개**라 최빈값은 전부 0 이다.
"최빈값보다 크다" 가 사실상 "0 이 아니다" 이고, **고를 자리가 없다.**

## `leftChars` 가 `left` 를 덮는다

ECMA-376 이다. `leftChars=0` 은 "들여쓰기 없음" 이라는 **선언**이므로 0 으로
읽는다 — 이 구별을 놓치면 들여쓰기를 명시적으로 지운 문단이 들여쓴 것으로
집계된다.

**첫 줄 들여쓰기(`firstLine`)는 쓰지 않는다.** 그것은 문단의 첫 줄만 들여쓰는
조판이고 블록 전체의 들여쓰기가 아니다.

## 대상에서 빼는 것

```text
목록      numPr 이 들여쓰기를 만든다 — 인용과 근거가 겹친다
제목      자기 서식이 있다
표 셀     표 구조가 자리를 정한다
artifact  글자가 없다
```

최빈값 계산과 판정 대상이 **같은 범위**다. 다르면 기준선이 판정 대상과 다른
모집단에서 나온다.
"""

from __future__ import annotations

import collections
import dataclasses
from typing import Mapping, Sequence, Tuple

from .. import ir0
from .walk import Site

# `StyleRef.key` 는 `w:name` 을 소문자로 모으고 공백을 없앤 값이다.
# **`styleId` 를 보지 않는다** — 같은 `w:name` 이 문서마다 다른 ID 를 갖는다.
_QUOTE = "quote"


@dataclasses.dataclass(frozen=True)
class QuoteLabel:
    """인용 문단 하나."""

    path: str
    source: str            # declared | indent
    evidence: str
    indent: int = 0


def indent(para: ir0.Paragraph) -> int:
    """왼쪽 들여쓰기. `leftChars`(1/100 자)가 `left`(twip)를 덮는다.

    `firstLine` 은 쓰지 않는다 — 첫 줄만 들여쓰는 조판이고 블록의 들여쓰기가
    아니다.
    """
    prop = para.props.get("pPr/ind")
    if prop is None:
        return 0
    chars = prop.get("leftChars")
    if chars:
        try:
            return int(int(chars) * 2.4)      # 1 자 ≈ 240 twip
        except ValueError:
            return 0
    try:
        return int(prop.get("left"))
    except (TypeError, ValueError):
        return 0


def _plain(sites: Sequence[Site], taken: Mapping[str, str]):
    """본문 문단. 목록·제목·표 셀·artifact 를 뺀다."""
    return [site for site in sites
            if site.container == "body"
            and site.path not in taken
            and site.para.text.strip()]


def label(sites: Tuple[Site, ...],
          taken: Mapping[str, str] = None) -> Tuple[QuoteLabel, ...]:
    """인용 라벨을 문서 순서로 낸다.

    `taken` 은 대상에서 뺄 경로다 — 제목(D3)과 목록·artifact(DB)의 라벨이
    들어온다. 그래서 **`D3 ≺ DQ` 와 `DB ≺ DQ` 는 진짜 의존**이다.
    """
    plain = _plain(sites, taken or {})
    if not plain:
        return ()
    counts = collections.Counter(indent(site.para) for site in plain)
    # 최빈값이 여럿이면 **작은 쪽**을 쓴다. 결정적이어야 한다
    best = min(value for value, count in counts.items()
               if count == max(counts.values()))

    found = []
    for site in plain:
        if site.para.style.key == _QUOTE:
            found.append(QuoteLabel(path=site.path, source="declared",
                                    evidence="style=quote",
                                    indent=indent(site.para)))
            continue
        here = indent(site.para)
        if here > best:
            found.append(QuoteLabel(
                path=site.path, source="indent",
                evidence="들여쓰기 %d > 최빈값 %d" % (here, best),
                indent=here))
    return tuple(found)
