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

## 임시 노드 — 이름이 `Unlowered` 로 시작한다

ℓ 이 아직 구조로 내리지 못한 자리라는 표시다. 3단계가 끝나면(Q-90d) **하나도
남지 않아야 한다.**

```text
Unlowered         블록 — 빌린 블록 함수(`emit._group`·`emit._chart_table`)가
                  낸 문자열 하나. 표 · 그림 묶음 · 차트 · 목록 안의 목록 아닌
                  묶음 (Q-90c 까지)
UnloweredInline   인라인 — 서식과 이스케이프가 끝난 글자 (Q-90d 까지)
UnloweredNest     목록 안에서 **낸 항목 없이** 나온 하위 목록. 붙을 부모
                  항목이 없어 GFM 목록 노드에 못 담는다
```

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


# ── 인라인 ──────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class UnloweredInline:
    """**임시 노드** — 서식과 이스케이프가 이미 끝난 글자 (Q-90d 까지)."""

    text: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Strong:
    """굵게 `**…**`."""

    inlines: Tuple["Inline", ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Emph:
    """기울임 `*…*`."""

    inlines: Tuple["Inline", ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Image:
    """그림 `![alt](url)`. `url` 은 내보낼 이름이다 (`_Pen.image`).

    §7-5 는 이 칸을 `src` 라 적었지만 모든 노드의 `src` 는 IR₁ 경로라서
    이름을 `url` 로 둔다.
    """

    url: str
    alt: str = ""
    src: str = ""


Inline = Union[UnloweredInline, Strong, Emph, Image]


# ── 블록 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class PageMark:
    """쪽 표식 — 그 블록이 여는 쪽. 걸친 블록은 범위다 (D-35)."""

    first: int
    last: int
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Heading:
    """제목. `level` 은 이미 1~6 이다 — 접는 것은 ℓ 이 한다 (D-63 · D-85)."""

    level: int
    inlines: Tuple[Inline, ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Paragraph:
    """문단."""

    inlines: Tuple[Inline, ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class MathBlock:
    """식 번호가 붙은 수식 블록 `$$… \\tag{N}$$`."""

    tex: str
    tag: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class BlockQuote:
    """인용. 담은 블록의 줄마다 `> ` 가 붙는다."""

    blocks: Tuple["Block", ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class ListItem:
    """목록 항목. `marker` 는 ℓ 이 고른 표지 그대로다 (S-2).

    첫 블록이 표지 뒤에 오고, 나머지 블록과 하위 목록은 표지 폭만큼
    들여 찍힌다.
    """

    marker: str
    blocks: Tuple["Block", ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class UnloweredNest:
    """**임시 노드** — 목록 안에서 **낸 항목 없이** 나온 하위 목록.

    붙을 부모 항목이 없으므로 `ListItem` 에 못 담는다. `width` 칸만큼 들여
    찍는다 — 지금 출력의 꼴이다. 꼴을 바꾸는 것은 판단 변경이다.

    임시 노드 — Q-94(4-4)에서 꼴을 정준형으로 바꾸며 없앤다 · 90d 왕복 검사의 알려진 예외.
    """

    width: int
    inner: "List"
    src: str = ""


@dataclasses.dataclass(frozen=True)
class List:
    """목록 — **한 블록**이다(촘촘한 목록).

    `items` 에는 항목 말고 임시 노드 둘이 들어올 수 있다 — 목록 안의 목록
    아닌 묶음(`Unlowered`)과 `UnloweredNest`.
    """

    items: Tuple[Union[ListItem, Unlowered, UnloweredNest], ...]
    src: str = ""


Block = Union[Unlowered, FootnoteDef, PageMark, Heading, Paragraph,
              MathBlock, BlockQuote, List]


@dataclasses.dataclass(frozen=True)
class Document:
    """문서 — 머리글 하나와 **평평한** 블록 열.

    절은 IR₂ 에 노드가 없다. 제목은 잎이고 수준만 남는다 (§7-4).
    """

    front: Front
    blocks: Tuple[Block, ...] = ()
    src: str = ""
