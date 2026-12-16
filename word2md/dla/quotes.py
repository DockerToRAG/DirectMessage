# -*- coding: utf-8 -*-
"""DQ — 인용 문단. **선언만 본다** (D-169).

```text
style.key == 'quote'              선언        provenance = style
```

## 들여쓰기로 추론하지 않는다

왼쪽 들여쓰기가 본문 최빈값보다 큰 문단을 인용으로 보던 갈래(문서 내 서열 ·
provenance heuristic)를 없앴다 (D-169). 들여쓰기는 인용 말고도 목록 이음과
서식 들여쓰기에 쓰여 인용이라는 뜻을 말하지 않는다 — 그 문단은 보통 문단이다.
그 갈래의 옛 근거는 `02_docs/13_indent_quote.md` 에 남아 있다.

**선언의 뜻은 넓히지 않는다.** 문단 스타일의 이름(`StyleRef.key`)이 `quote`
인 문단만 본다 — 다른 스타일 이름이나 다른 신호를 더하지 않는다.

## 대상에서 빼는 것

```text
목록      DB 의 목록 항목 라벨이 먼저다
제목      자기 서식이 있다
표 셀     표 구조가 자리를 정한다
artifact  글자가 없다
```
"""

from __future__ import annotations

import dataclasses
from typing import Mapping, Sequence, Tuple

from .walk import Site

# `StyleRef.key` 는 `w:name` 을 소문자로 모으고 공백을 없앤 값이다.
# **`styleId` 를 보지 않는다** — 같은 `w:name` 이 문서마다 다른 ID 를 갖는다.
_QUOTE = "quote"


@dataclasses.dataclass(frozen=True)
class QuoteLabel:
    """인용 문단 하나."""

    path: str
    source: str            # declared — 선언 갈래 하나뿐이다 (D-169)
    evidence: str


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
    return tuple(QuoteLabel(path=site.path, source="declared",
                            evidence="style=quote")
                 for site in _plain(sites, taken or {})
                 if site.para.style.key == _QUOTE)
