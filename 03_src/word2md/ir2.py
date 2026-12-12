# -*- coding: utf-8 -*-
"""IR₂ — MD AST. **즉시 Markdown 으로 찍을 수 있는 수준**의 트리다 (D-122).

명세: `02_docs/설계회의_2026-12-12_트리기반_변환틀.md` §7-5.

```text
IR₁ ──ℓ (lower.py)──▶ IR₂ ──E (emit.py)──▶ Markdown
```

**지금 걸음이 쓰는 노드만 둔다.** §7-5 의 나머지 노드는 그것을 쓰는 걸음이
더한다 — 미리 두면 아무도 만들지 않는 노드가 E 의 규칙에 남는다.

## `src`

모든 노드는 `src` 를 가진다 — 그 노드를 낸 **IR₁ 노드의 경로**다. 가리킬
IR₁ 노드가 없으면 빈 값이다. 출력의 한 조각에서 IR₁ 로 거슬러 올라가는
끈이다.

## `Unlowered` 는 임시 노드다

블록 함수(`emit._group`·`emit._paragraph`)가 낸 **문자열 하나**를 그대로
담는다. ℓ 이 아직 구조 노드로 내리지 못한 자리라는 표시이고, 3단계가 끝나면
(Q-90d) **하나도 남지 않아야 한다.**

§7-5 의 `HtmlBlock`·`RawInline` 과 섞지 않는다. 그 둘은 GFM 이 원문을 그대로
담는 **정식 노드**이고, 이것은 하강이 덜 된 자리다.
"""

from __future__ import annotations

import dataclasses
from typing import Tuple, Union


@dataclasses.dataclass(frozen=True)
class Front:
    """머리글(YAML frontmatter) — **두 열**이다 (`emitter.md` §3 Q1).

    `doc_title` 이 비어 있으면 그 열이 없다는 뜻이다.
    """

    source_file: str
    doc_title: str = ""
    src: str = ""


@dataclasses.dataclass(frozen=True)
class FootnoteDef:
    """각주 정의 `[^label]: text`.

    자리는 ℓ 이 정한다 — 그 각주를 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝.
    `label` 은 보이는 번호다. 참조와 정의는 `w:id` 로 짝짓는다 (D-62).
    """

    label: str
    text: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Unlowered:
    """**임시 노드** — 아직 내리지 못한 블록. 블록 함수가 낸 문자열 하나다."""

    text: str
    src: str = ""


Block = Union[Unlowered, FootnoteDef]


@dataclasses.dataclass(frozen=True)
class Document:
    """문서 — 머리글 하나와 **평평한** 블록 열.

    절은 IR₂ 에 노드가 없다. 제목은 잎이고 수준만 남는다 (§7-4).
    """

    front: Front
    blocks: Tuple[Block, ...] = ()
    src: str = ""
