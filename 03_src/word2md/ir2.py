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
끈이다. 표 칸(`Cell`)만은 **원점 칸 경로**다 — 병합으로 되풀이한 칸이 같은
원점을 가리켜야 하기 때문이다 (D-136 · 아래 `Cell`).

## 인라인은 노드다 (Q-90d)

글자는 `Text` 이고 서식은 `Emph` · `Strong` · `Code` 다. **이스케이프는 E 가
위치만 보고 한다** — 블록의 줄 머리(`Paragraph` 의 첫 글자)와 표 칸 안
(`Cell`). 그래서 `Text` 는 이스케이프하지 않은 글자를 담는다.

## 임시 노드 — 이름이 `Unlowered` 로 시작한다

ℓ 이 아직 구조로 내리지 못한 자리라는 표시다.

```text
UnloweredInline   인라인 — 서식과 이스케이프가 끝난 글자. **행 한 줄
                  (D-18 · D-73)에서 구조로 같은 바이트가 안 나오는 자리**만
                  남는다 (`lower._joined`)
UnloweredNest     목록 안에서 **낸 항목 없이** 나온 하위 목록. 붙을 부모
                  항목이 없어 GFM 목록 노드에 못 담는다
UnloweredGlue     블록 여럿을 **빈 줄로 이은 한 블록**. 목록 항목 · 행 한
                  줄 안의 차트(제목 + 표)가 지금 그 꼴이다
```

블록 임시 노드 `Unlowered`(빌린 블록 함수가 낸 문자열)는 Q-90c 에서 없앴다 —
표 · 행 묶음 · 그림 묶음 · 차트가 구조 노드로 내려온다.

§7-5 의 `HtmlBlock`·`RawInline` 과 섞지 않는다. 그 둘은 GFM 이 원문을 그대로
담는 **정식 노드**이고, 이것은 하강이 덜 된 자리다.
"""

from __future__ import annotations

import dataclasses
from typing import Tuple, Union


@dataclasses.dataclass(frozen=True)
class Front:
    """머리글(YAML frontmatter) — 두 열과 머리말·꼬리말 목록 둘이다.

    두 열은 `emitter.md` §3 Q1, 목록은 D-140 이다 — 머리말·꼬리말은 본문에서
    빼고 그 글자를 여기 둔다. 고르는 규칙은 ℓ 이 가진다 (`lower._pages`).
    `doc_title` 이 비어 있거나 목록이 비어 있으면 그 열이 없다는 뜻이다.
    """

    source_file: str
    doc_title: str = ""
    src: str = ""
    page_header: Tuple[str, ...] = ()
    page_footer: Tuple[str, ...] = ()


@dataclasses.dataclass(frozen=True)
class FootnoteDef:
    """각주 정의 `[^label]: text`.

    자리는 ℓ 이 정한다 — 그 각주를 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝.
    `label` 은 보이는 번호다. 참조와 정의는 `w:id` 로 짝짓는다 (D-62).
    """

    label: str
    text: str
    src: str = ""


# ── 인라인 ──────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class UnloweredInline:
    """**임시 노드** — 서식과 이스케이프가 이미 끝난 글자. E 는 그대로 찍는다.

    행 한 줄에서 구조로 같은 바이트가 안 나오는 자리만 쓴다 (`lower._joined`).
    """

    text: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Text:
    """글자. **이스케이프하지 않은 글자**를 담는다 — E 가 위치를 보고 피한다."""

    text: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Code:
    """코드 `` `…` ``."""

    text: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Link:
    """링크 `[…](url)`."""

    url: str
    inlines: Tuple["Inline", ...] = ()
    src: str = ""


@dataclasses.dataclass(frozen=True)
class FootnoteRef:
    """각주 참조 `[^label]`. `label` 은 보이는 번호다 (D-62)."""

    label: str
    src: str = ""


@dataclasses.dataclass(frozen=True)
class MathInline:
    """수식 `$tex$`. `display` 면 `$$tex$$` 다 — 문단 안에 든 블록 수식이다."""

    tex: str
    display: bool = False
    src: str = ""


@dataclasses.dataclass(frozen=True)
class RawInline:
    """원문 그대로 찍는 조각 — 표 칸 안의 줄바꿈 `<br>`."""

    html: str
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


Inline = Union[Text, Emph, Strong, Code, Link, Image, FootnoteRef,
               MathInline, RawInline, UnloweredInline]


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
    들여 찍힌다. 하위 목록이 아닌 둘째 블록부터는 앞에 빈 줄이 온다
    (D-149). 문단도 목록도 아닌 첫 블록은 둘째 줄부터 들여 찍힌다 (D-149
    보강).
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

    `items` 에는 항목 말고 두 가지가 들어올 수 있다 — `UnloweredNest` 와,
    목록 안의 목록 아닌 묶음이 낸 **블록**이다. 뒤의 것은 들여 쓰지 않고 한
    줄씩 붙는다 (GFM 목록 노드에 못 담는 꼴이다). IR₁ 의 목록 묶음은 항목과
    목록만 담으므로(`tree._nest_list`) 지금 트리에서는 오지 않는다.
    """

    items: Tuple[Union[ListItem, UnloweredNest, "Block"], ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Cell:
    """표 칸 — **인라인만** 담는다. 여러 문단은 `RawInline("<br>")` 로 잇는다.

    칸 글자를 만드는 판단(목록 표지 · 중첩 표 참조 · 그림 · 머리 굵게
    벗기기)은 ℓ 이 끝냈다. `|` 를 피하는 것은 E 다 — 칸 안이라는 위치다.

    `src` 는 **원점 칸 경로**(`body[15].r45c1`)다 — IR₁ 노드가 아니라 그
    잎들을 담은 칸이다. 병합 원형이 덮는 자리는 모두 같은 원점을 가리킨다
    (D-136 · 회의록 §7-5 결정 8 의 주의 2). 덮는 칸이 없는 자리 · 빈 머리
    행 · 차트 캐시의 칸은 빈 값이다.
    """

    inlines: Tuple[Inline, ...] = ()
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Row:
    """표의 행. 칸 수는 표의 `align` 길이와 같다."""

    cells: Tuple[Cell, ...]
    src: str = ""


@dataclasses.dataclass(frozen=True)
class Table:
    """GFM 표 — **한 블록**이다. 행 사이에 빈 줄이 들어가면 표가 끊긴다.

    `align` 은 열마다 하나 — `"center"` 면 `:---:`, 빈 값이면 `---` 다.
    `head` 는 첫 행(GFM 머리)이고 `rows` 가 그 아래다. 머리를 무엇으로 둘지
    (빈 머리 행 · D-92)는 ℓ 이 정했다.
    """

    align: Tuple[str, ...]
    head: Row
    rows: Tuple[Row, ...] = ()
    src: str = ""


@dataclasses.dataclass(frozen=True)
class UnloweredGlue:
    """**임시 노드** — 블록 여럿을 **빈 줄로 이어 한 블록**으로 찍는다.

    차트(제목 문단 + 표)가 목록 항목이나 행 한 줄 안에 놓이면 지금 출력은
    둘을 **한 블록**으로 낸다. 항목의 둘째 블록부터는 표지 폭만큼 들여
    찍히고, 행 한 줄은 블록을 하나씩 세고 잇으므로 둘로 나누면 꼴이
    바뀐다 — 꼴을 바꾸는 것은 판단 변경이다. 블록 자리(문서 · 인용)에서는
    ℓ 이 풀어 두 블록으로 둔다 — 찍은 바이트가 같다.
    """

    blocks: Tuple["Block", ...]
    src: str = ""


Block = Union[FootnoteDef, PageMark, Heading, Paragraph, MathBlock,
              BlockQuote, List, Table, UnloweredGlue]


@dataclasses.dataclass(frozen=True)
class Document:
    """문서 — 머리글 하나와 **평평한** 블록 열.

    절은 IR₂ 에 노드가 없다. 제목은 잎이고 수준만 남는다 (§7-4).
    """

    front: Front
    blocks: Tuple[Block, ...] = ()
    src: str = ""
