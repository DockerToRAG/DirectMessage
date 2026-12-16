# -*- coding: utf-8 -*-
"""E — IR₂ 를 Markdown 으로 찍는다 · 그리고 `render`.

명세: `02_docs/spec/emitter.md`.

```text
IR₁ ──ℓ (lower.py)──▶ IR₂ ──E (이 모듈)──▶ Markdown
```

`render` 는 ℓ 의 상태(`lower._Pen`)를 만들고, ℓ 로 IR₂ 를 만든 뒤, E
(`_write`)로 찍는다 (D-122 · Q-90a … Q-90d). 인라인까지 ℓ 이 내리므로
(Q-90d) E 는 IR₀ 를 읽지 않는다.

## E 는 판단하지 않는다

노드 종류마다 규칙 하나다 (회의록 §7-5). 블록 사이는 빈 줄 하나이고, 글자가
없는 블록은 건너뛰고, 끝의 빈 줄은 지운다.

## 이스케이프 — 본문 특수 글자는 늘, 그 밖은 위치만 본다 (Q-90d · D-170)

```text
본문 글자       `$` · `*` · `_` — 자리와 상관없이 늘 막는다 (D-170)
               글자 `\\` — 출력에서 바로 뒤가 ASCII 문장부호일 때만 (D-170 보탬 ①)
블록의 줄 머리   문단의 첫 글자 노드 — 줄 머리 표지(`_LEAD`)를 피한다
표 칸 안        글자 · 코드 — `|` 를 피한다 · 수식 — `|` 를 `\\vert` 로 (F-131)
링크 주소 안    `(` · `)` — 주소가 일찍 닫히거나 닫히지 않게 (F-122)
```

**본문 글자**는 글자 노드(`ir2.Text`)와 각주 정의의 글 · 그림의 대체 글자다
(D-170 보탬 ②) — 문단 · 제목 · 목록 항목 · 표 칸 · 캡션 · 인용 · 링크 글자가
모두 글자 노드로 온다. 막지
않으면 글자 `$` 가 수식 표지와 짝을 지어 수식으로 읽히고(F-129) `*…*` ·
`_…_` 가 강조로 읽힌다 — 회의록 §7-5 의 "본문 글자 속 특수 문자를 기계적으로
이스케이프한다" 를 이 세 글자에 건다. 강조 런 안 글자의 머리 · 꼬리 `*`
(F-120)와 줄 머리의 `*` 표지도 이 규칙으로 막힌다. 수식 · 코드 · 링크와
그림의 주소 · E 가 만드는 표지(목록 표지 · `[^…]` · `[Page_n]` · 강조 표지) ·
`RawInline` 은 막지 않는다. 그림의 대체 글자는 끝 글자의 바로 뒤가 닫는
`]` 다.

본문 글자의 `\\` 는 **출력에서 바로 뒤가 ASCII 문장부호**일 때만 `\\\\` 로
막는다 (D-170 보탬 ①) — CommonMark 는 그 자리의 `\\` 를 막음으로 읽어 글자
`\\` 를 잃는다(`R\\&D` → `R&D`). 바로 뒤는 같은 글자 노드의 다음 글자이고,
노드 끝이면 E 가 이어 찍는 글자다 — 강조 닫기 · 링크 글자 끝 `]` · 다음
노드(`_inlines` 가 뒤에서부터 찍어 넘긴다). 막은 글자(`\\$` · `\\*` · `\\_` ·
칸의 `\\|`) 앞의 `\\` 도 문장부호 앞이다. 그 밖의 `\\`(글자 · 숫자 · 공백 앞)는
그대로다. **줄 끝의 `\\`** 는 막지 않는다 — CommonMark 의 줄바꿈 표지 자리이고
그 규칙 밖이다.

그 밖은 위치만 본다 — 글자가 어디서 왔는지는 보지 않고, 같은 자리면 같게
피한다. 줄 머리는
**블록의 첫 줄 머리**다. 블록 안 줄바꿈 뒤는 줄 머리로 보지 않는다 (지금
출력의 꼴이다). 행 한 줄(`lower._row`)의 뒷칸처럼 블록이 줄 가운데에 놓이면
부르는 쪽이 그 자리를 알려 준다 (`_line`).

제품이 부르지 않는 표 함수 셋(`_grid` · `_cell_paths` · `_order`)이 남아
있다 — Q-90c 전부터 부르는 곳이 없고, `_grid` 는 측정 도구가 부른다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Tuple

from . import grid, ir0, ir2, lower
from .ir1 import tree

# 줄 머리에서 뜻을 가지는 글자. **줄 머리에서만** 피한다 — 넘치게 피하면
# 정답지와 어긋난다 (`L1_spec02:160` 의 `※` 는 그대로다). `*` 는 여기 없다 —
# 본문 글자의 `*` 는 자리와 상관없이 막으므로(`_body` · D-170) 줄 머리에
# 막지 않은 `*` 가 남지 않는다.
# `N)` 도 `N.` 처럼 순서 목록 표지다 (D-143). 표지 뒤가 공백이거나 **줄
# 끝**이면 표지다 — 글자 없이 표지만 있는 줄도 CommonMark 는 빈 목록 항목 ·
# 빈 제목으로 읽는다 (F-101)
_LEAD = re.compile(r"^(\s*)([#>+-]|\d+[.)])(\s|\Z)")

# CommonMark 가 막음으로 읽는 ASCII 문장부호 — 그 앞의 `\` 는 글자가 아니다
_PUNCT = "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~"

# 본문 글자에서 막는 글자 — 수식 표지 `$` 와 강조 표지 `*` · `_` 는 늘 (D-170),
# 글자 `\` 는 바로 뒤가 ASCII 문장부호일 때 (D-170 보탬 ①)
_BODY = re.compile(r"[$*_]|\\(?=[%s])" % re.escape(_PUNCT))


def _escape(text: str) -> str:
    out = text.replace("|", r"\|")
    return out


def _body(text: str, after: str = "") -> str:
    """본문 글자를 `\\` 로 막는다 (D-170 · 보탬 ①).

    `$` · `*` · `_` 는 자리를 보지 않고 늘 막는다 — 수식이 있는 문서인지와
    상관없다. 글자 `\\` 는 **출력에서** 바로 뒤가 ASCII 문장부호일 때만 막는다.
    막은 글자는 `\\` 로 시작하므로 그 앞의 `\\` 도 문장부호 앞이다. 끝 글자
    `\\` 의 바로 뒤는 E 가 이 글자 뒤에 찍는 글자다(`after` — 강조 닫기 · 링크
    글자 끝 `]` · 다음 노드). `after` 가 비었으면 줄 끝이고 막지 않는다.
    막는 `\\` 는 문장부호 앞이다 — CommonMark 의 역슬래시 이스케이프다.
    """
    out = _BODY.sub(lambda found: "\\" + found.group(0), text)
    if text.endswith("\\") and after[:1] and after[0] in _PUNCT:
        out += "\\"
    return out


def _lead_escape(text: str, end: bool = True) -> str:
    """줄 머리 표지를 막는다. `end` 는 `text` 의 끝이 **줄 끝**인가다.

    뒤에 글자 아닌 노드(강조 · 그림 …)가 이어지면 거짓이다 — 표지 바로
    뒤가 공백도 줄 끝도 아니면 표지가 아니다 (`1.**굵게**`).
    """
    found = _LEAD.match(text)
    if not found or not (found.group(3) or end):
        return text
    # `\` 는 표지의 **문장부호 앞**에 둔다 (F-81). CommonMark 는 ASCII
    # 문장부호만 이스케이프로 읽으므로 숫자 앞에 두면 `\` 가 글자로 남는다.
    # 표지는 문장부호로 끝난다 — `-` 처럼 하나뿐이면 그 앞이 곧 표지 앞이다
    mark = found.group(2)
    return "%s%s\\%s%s%s" % (found.group(1), mark[:-1], mark[-1],
                             found.group(3), text[found.end():])


@dataclasses.dataclass(frozen=True)
class Output:
    markdown: str = ""
    # (IR₀ 의 원본 경로, 내보낼 이름). 미디어를 쓰는 쪽이 이 짝을 쓴다
    media: Tuple[Tuple[str, str], ...] = ()
    # **h7 이상이 `######` 로 접힌 자리** (D-63 (a)② · D-85 · D-124).
    # `(경로, 접기 전 `#` 개수 = 1 + 절 깊이)` 이고 문서 순서다 (D-132).
    # Markdown 에 `#` 이 여섯까지만 있으므로 접는 것 자체는 피할 수 없다 —
    # **조용히 접지 않는 것**이 그 결정의 요구다
    folded: Tuple[Tuple[str, int], ...] = ()


def _grid(table: ir0.Table):
    """병합을 푼 격자. **논리 열 기준으로** 값을 반복한다 (D-39).

    폭과 되풀이 횟수를 `grid.layout` 하나에서 받는다. 전에는 격자 열 수
    (`max_r(Σ gridSpan)`)로 잡아, 다른 행이 격자를 쪼개서 생긴 `gridSpan`
    까지 병합으로 읽었다 (**F-23** · 1,789셀 중 180셀 · 6,919자).
    """
    return [list(line) for line in grid.layout(table)]


def _cell_paths(members, owner: str) -> Dict[str, List[str]]:
    found: Dict[str, List[str]] = {}
    for item in members:
        if isinstance(item, tree.Group):
            for node in item.nodes():
                found.setdefault(node.parent, []).append(node.path)
        elif item.path != owner:
            found.setdefault(item.parent, []).append(item.path)
    return found


def _order(path: str) -> Tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", path))


def _write(document: ir2.Document) -> str:
    """E — IR₂ 를 Markdown 으로. **노드 종류마다 규칙 하나**다 (회의록 §7-5).

    판단하지 않는다. 블록 사이는 빈 줄 하나이고, 글자가 없는 블록은
    건너뛰고, 끝의 빈 줄은 지운다. 머리글(YAML frontmatter)은 내지 않는다 —
    출력은 첫 본문 블록부터다 (D-151).
    """
    out: List[str] = []
    for block in document.blocks:
        text = _BLOCK[type(block)](block)
        if not text.strip():
            continue
        out.append(text)
        out.append("")
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out) + "\n"


def _inlines(items, cell: bool = False, after: str = "") -> str:
    """인라인 열 — 종류마다 규칙 하나를 차례로 잇는다.

    `cell` 은 **표 칸 안**이라는 위치다. 칸 안의 글자는 `|` 를 피한다 —
    안 피하면 칸 경계로 읽힌다. `after` 는 이 열 **뒤에** E 가 찍는 글자다
    (강조 닫기 · 링크 글자 끝 `]`). 글자 노드는 바로 뒤에 찍히는 글자를 받아
    끝 글자 `\\` 를 막을지 정한다(`_body` · D-170 보탬 ①) — 그래서 뒤에서부터
    찍는다. 찍는 규칙은 노드 종류마다 하나 그대로다.
    """
    out: List[str] = []
    follow = after
    for item in reversed(items):
        rule = _INLINE[type(item)]
        piece = (rule(item, cell, follow) if isinstance(item, ir2.Text)
                 else rule(item, cell))
        out.append(piece)
        follow = piece or follow
    return "".join(reversed(out))


def _text(text: str, cell: bool, after: str = "") -> str:
    """글자 노드 — 본문 글자를 막고(`_body`) 표 칸 안이면 `|` 도 막는다.

    `after` 는 이 노드 뒤에 E 가 찍는 글자다 (`_inlines`).
    """
    out = _body(text, after)
    return _escape(out) if cell else out


# LaTeX 토큰 — 명령(`\` + 영문자 열) · 막음 글자(`\` + 글자 하나) · 글자 하나
_TEX_TOKEN = re.compile(r"\\[A-Za-z]+|\\.|.", re.S)


def _bars(tex: str) -> str:
    """표 칸 안 수식의 막대 — `\\|` 는 `\\Vert`, 그 밖의 `|` 는 `\\vert` (F-131).

    GFM 은 수식을 모르므로 칸 안 수식의 막지 않은 `|` 를 칸 경계로 읽는다.
    LaTeX 에서 같은 기호라 렌더링이 그대로이고 `|` 글자가 남지 않는다. GFM
    막음 `\\|` 는 쓰지 않는다 — 수식 렌더러가 표의 막음을 풀지 않으면 이중
    막대로 읽는다. 명령 뒤에 글자가 바로 오면 공백 하나를 둔다 — 붙으면 다른
    명령 이름이 된다(`A\\vert B`). 글자는 `isalpha` 로 가른다 — 수식 모드의
    공백은 뜻이 없어 넉넉히 둔다. `\\text{…}` 안은 글 모드라 `\\vert` 가
    오류다 — 그대로 둔다. IR₂ 의 수식은 그대로다 — 바꾸는 것은 E 의 표기다
    (D-122).
    """
    tokens = _TEX_TOKEN.findall(tex)
    out: List[str] = []
    depth = 0           # `\text{…}` 안이면 그 중괄호 깊이
    for index, token in enumerate(tokens):
        if depth:
            depth += {"{": 1, "}": -1}.get(token, 0)
        elif token == "{" and index and tokens[index - 1] == "\\text":
            depth = 1
        elif token in ("|", "\\|"):
            after = tokens[index + 1] if index + 1 < len(tokens) else ""
            token = "\\vert" if token == "|" else "\\Vert"
            if after[:1].isalpha():
                token += " "
        out.append(token)
    return "".join(out)


def _emphasis(node, cell: bool, mark: str) -> str:
    """강조 런 — `mark` 로 감싼다.

    안 글자의 `*` 는 글자 노드의 규칙(`_body`)이 막는다 — 감싼 글자가 `*` 로
    시작하거나 끝나 그 `*` 가 표지와 한 구분자 열이 되는 꼴(`*** 기업명…**` ·
    F-120)도 그 규칙으로 막힌다 (D-170). 안 글자의 끝 `\\` 는 닫는 표지 앞이라
    막는다 (D-170 보탬 ①). IR₂ 글자 노드는 원문 글자 그대로다 — 막음은 E 의
    표기다 (D-122 · D-158 ③).
    """
    return mark + _inlines(node.inlines, cell, mark) + mark


def _url(url: str) -> str:
    """링크 주소 — `(` · `)` 를 `\\(` · `\\)` 로 막는다 (F-122).

    CommonMark 는 주소의 짝 없는 `)` 에서 링크를 닫아 나머지를 본문 글자로
    읽고, 짝 없는 `(` 가 있으면 링크를 닫지 못한다. 짝을 세지 않고 괄호마다
    막는다 — 짝을 이룬 괄호도 막아도 같게 읽힌다. `\\` 는 문장부호 앞이다
    (D-143). IR₂ 의 주소는 원문 그대로다 — 막음은 E 의 표기다 (D-122).
    """
    return url.replace("(", "\\(").replace(")", "\\)")


def _lead(items) -> str:
    """**블록의 줄 머리**에서 시작하는 인라인 열 — 줄 머리 표지를 피한다.

    앞에 이어진 글자 노드를 함께 본다. 표지(`1.`)와 뒤 공백이 두 노드에
    걸칠 수 있다. 앞이 글자 노드가 아니면(강조 · 그림 · 임시 인라인 …) 그
    노드의 표지가 줄 머리이고 피할 것이 없다. 글자 노드가 블록의 전부면
    그 끝이 줄 끝이다 — 표지만 있는 줄도 피한다 (F-101). 앞 글자 노드도 본문
    글자다 — 막음(`_body`)을 먼저 하고 줄 머리를 본다 (D-170). 그 끝 글자
    `\\` 는 뒤 노드가 찍은 글자를 본다 (D-170 보탬 ①).
    """
    count = 0
    while count < len(items) and isinstance(items[count], ir2.Text):
        count += 1
    head = "".join(item.text for item in items[:count])
    rest = _inlines(items[count:])
    return _lead_escape(_body(head, rest), count == len(items)) + rest


def _line(block, head: bool = True) -> str:
    """블록 하나. `head` 가 거짓이면 **첫 줄이 줄 머리가 아니다** — 위치다.

    행 한 줄(`lower._row`)이 블록을 한 줄에 이을 때 뒤에 붙는 블록이
    그렇다. 그 블록의 첫 줄 머리는 피하지 않는다.
    """
    if not head and isinstance(block, ir2.Paragraph):
        return _inlines(block.inlines)
    if not head and isinstance(block, ir2.BlockQuote):
        return _quote(block, head)
    return _BLOCK[type(block)](block)


def _page(node: ir2.PageMark) -> str:
    """쪽 표식. 한 쪽이면 `[Page_n]`, 걸쳤으면 `[Page_a-b]`."""
    if node.first == node.last:
        return "[Page_%d]" % node.first
    return "[Page_%d-%d]" % (node.first, node.last)


def _quote(node: ir2.BlockQuote, head: bool = True) -> str:
    """인용 — 담은 블록을 찍고 **줄마다** `> ` 를 붙인다.

    담은 첫 블록의 첫 줄은 인용의 첫 줄과 같은 자리다(`head`). 뒤 블록은
    새 줄에서 시작한다.
    """
    inner = "\n\n".join(_line(block, head or index > 0)
                         for index, block in enumerate(node.blocks))
    return "\n".join("> " + line for line in inner.split("\n"))


def _list_lines(node: ir2.List, pad: str) -> List[str]:
    """목록의 줄. `pad` 는 바깥 항목들의 표지 폭을 더한 들여쓰기다.

    항목은 `_item_lines` 가 찍는다 (D-148 · D-149). 항목 아닌 둘은 지금 꼴
    그대로 찍는다 — 목록 안의 목록 아닌 묶음이 낸 블록은 들여 쓰지 않고,
    `UnloweredNest` 는 제 폭만큼 들여 쓴다.
    """
    out: List[str] = []
    for entry in node.items:
        if isinstance(entry, ir2.ListItem):
            out.extend(_item_lines(entry, pad))
        elif isinstance(entry, ir2.UnloweredNest):
            out.extend(_list_lines(entry.inner, pad + " " * entry.width))
        else:
            out.append(_BLOCK[type(entry)](entry))
    return out


def _item_lines(item: ir2.ListItem, pad: str) -> List[str]:
    """항목 하나. 첫 블록은 표지 뒤, 나머지 블록과 하위 목록은 **표지 폭**만큼.

    근거: 정답지가 불릿 아래는 2칸(`L1_spec02:143`), 번호 아래는 3칸
    (`L2_complex:150`)으로 들여쓴다. `- ` 는 두 글자, `1. ` 은 세 글자다 —
    자식이 부모 표지 **뒤**에서 시작하는 것이 CommonMark 의 모양이다.

    **둘째 블록부터(하위 목록 제외)는 앞에 빈 줄을 두고 그 블록의 모든 줄을
    표지 폭만큼 들여 쓴다** (D-149). 빈 줄 없이 붙이면 CommonMark 가 그
    블록을 앞 문단의 이어짐(lazy continuation)으로 읽어 문단 둘이 한 문단이
    된다. 블록 안의 빈 줄은 들여 쓰지 않는다 — 공백만 있는 줄도 빈 줄이다.
    **첫 블록은 표지 뒤에 찍는다.** 문단이면 이음 줄을 들여 쓰지 않는다 —
    CommonMark 가 같은 문단의 이어짐으로 읽는다. **문단도 목록도 아닌 첫
    블록(표 등)은 둘째 줄부터 표지 폭만큼 들여 쓴다** (D-149 보강) — 표의
    둘째 줄은 이어짐으로 읽히지 않아 들여 쓰지 않으면 항목 밖으로 떨어진다.

    **문단 바로 뒤의 하위 목록이 1 이 아닌 번호로 시작하면 앞에 빈 줄을
    둔다** (D-148). CommonMark 에서 그런 목록은 문단을 끊지 못해, 빈 줄이
    없으면 앞 문단의 이어짐으로 읽힌다. 하위 목록 일반에는 두지 않는다.
    """
    width = " " * len(item.marker + " ")
    out: List[str] = []
    for index, block in enumerate(item.blocks):
        if isinstance(block, ir2.List):
            if (index and isinstance(item.blocks[index - 1], ir2.Paragraph)
                    and _late(block)):
                out.append("")
            out.extend(_list_lines(block, pad + width))
        elif index == 0 and not isinstance(block, ir2.Paragraph):
            lines = _BLOCK[type(block)](block).split("\n")
            out.append("%s%s %s" % (pad, item.marker, lines[0]))
            out.extend(pad + width + line if line.strip() else ""
                       for line in lines[1:])
        elif index == 0:
            out.append("%s%s %s" % (pad, item.marker,
                                    _BLOCK[type(block)](block)))
        else:
            out.append("")
            out.extend(pad + width + line if line.strip() else ""
                       for line in _BLOCK[type(block)](block).split("\n"))
    return out


_ORDERED = re.compile(r"^([0-9]+)[.)]$")


def _late(node: ir2.List) -> bool:
    """1 이 아닌 번호로 시작하는 순서 목록인가 (D-148)."""
    first = node.items[0] if node.items else None
    found = (_ORDERED.match(first.marker)
             if isinstance(first, ir2.ListItem) else None)
    return found is not None and int(found.group(1)) != 1


def _pipe_row(row: ir2.Row) -> str:
    """표의 한 행 — 칸을 ` | ` 로 잇고 양끝에 `| ` · ` |` 를 붙인다."""
    return "| %s |" % " | ".join(_inlines(cell.inlines, True)
                                 for cell in row.cells)


def _pipe_table(node: ir2.Table) -> str:
    """GFM 표 — 머리 행 · 정렬 행 · 나머지 행을 **한 블록**으로."""
    rule = "| %s |" % " | ".join(":---:" if one == "center" else "---"
                                 for one in node.align)
    return "\n".join([_pipe_row(node.head), rule]
                     + [_pipe_row(row) for row in node.rows])


# 블록 노드를 찍는 규칙 — **종류마다 하나**다. 규칙이 없는 종류는 `KeyError`
# 로 멈춘다. 조용히 빠뜨리면 그 블록이 출력에서 사라진다. 목록 안의 노드
# (`ListItem` · `UnloweredNest`)는 들여쓰기를 받아야 하므로 `_list_lines` 가
# 찍는다
_BLOCK = {
    ir2.FootnoteDef: lambda node: "[^%s]: %s" % (node.label,
                                                 _body(node.text)),
    ir2.PageMark: _page,
    ir2.Heading: lambda node: "%s %s" % ("#" * node.level,
                                         _inlines(node.inlines)),
    ir2.Paragraph: lambda node: _lead(node.inlines),
    ir2.MathBlock: lambda node: "$$%s \\tag{%s}$$" % (node.tex, node.tag),
    ir2.BlockQuote: _quote,
    ir2.List: lambda node: "\n".join(_list_lines(node, "")),
    ir2.Table: _pipe_table,
    ir2.UnloweredGlue: lambda node: "\n\n".join(
        _BLOCK[type(block)](block) for block in node.blocks),
}

# 인라인 노드를 찍는 규칙 — 블록과 같은 원칙이다. 글자는 본문 글자 막음을
# 거친다 (`_body` · D-170). `cell` 은 표 칸 안이라는 위치이고 글자 · 코드 ·
# 수식이 그것을 본다 (코드는 `|` 만 · 수식은 `_bars`). 글자만 셋째 인자로
# 뒤에 찍히는 글자를 받는다 (`_inlines` · D-170 보탬 ①). 링크 주소는 괄호만
# 막는다 (`_url`). 그림의 대체 글자는 본문 글자 규칙으로 막고 — 끝 글자의
# 바로 뒤는 닫는 `]` 다 — 주소는 그대로 둔다 (D-170 보탬 ②)
_INLINE = {
    ir2.Text: lambda node, cell, after="": _text(node.text, cell, after),
    ir2.Code: lambda node, cell: "`%s`" % (_escape(node.text) if cell
                                           else node.text),
    ir2.Strong: lambda node, cell: _emphasis(node, cell, "**"),
    ir2.Emph: lambda node, cell: _emphasis(node, cell, "*"),
    ir2.Link: lambda node, cell: "[%s](%s)" % (
        _inlines(node.inlines, cell, "]"), _url(node.url)),
    ir2.Image: lambda node, cell: "![%s](%s)" % (_body(node.alt, "]"),
                                                 node.url),
    ir2.FootnoteRef: lambda node, cell: "[^%s]" % node.label,
    ir2.MathInline: lambda node, cell: (("$$%s$$" if node.display else "$%s$")
                                        % (_bars(node.tex) if cell
                                           else node.tex)),
    ir2.RawInline: lambda node, cell: node.html,
    ir2.UnloweredInline: lambda node, cell: node.text,
}


def render(doc: ir0.Document, labels, result,
           prefix: str = "media", read=None) -> Output:
    """IR₁ 트리를 Markdown 으로 — **ℓ 로 IR₂ 를 만들고 E 로 찍는다** (D-122).

    `prefix` 는 이미지 링크의 접두사다 (D-38). 기본값이 `media` 이므로
    `render(doc, labels, result)` 를 그대로 부르는 쪽은 전과 같다.

    `read` 는 미디어 파트의 바이트를 주는 함수다 (`target → bytes | None`).
    그림 이름의 확장자를 바이트 머리로 정하는 데 쓴다 (F-43). 주지 않으면
    `Target` 의 확장자 그대로다 — 묶음 없이 IR₀ 만 가진 쪽이 그렇게 부른다.
    """
    source: Dict[str, ir0.Paragraph] = {}
    for site in _sites(doc):
        source[site[0]] = site[1]
    tables = {site.path: site.table for site in _table_sites(doc)}

    # 각주 — **`w:id` 로 짝짓는다** (D-62 · F-1). 전에는 파트 순서로
    # 번호를 매겼고, 글자 없는 래퍼의 가짓수가 문서마다 달라 어긋났다 —
    # 실측 5문서 · 참조 78개가 다른 각주의 글자를 받았다.
    #
    # **보이는 번호는 차례대로** 매긴다 (정답지가 `[^1]`·`[^2]` 로 적는다).
    # 짝짓기만 id 로 하고 표시는 글자 있는 각주의 순서다
    #
    # **미주는 `e` + `w:id`** 다 (D-140). 각주와 `w:id` 공간이 따로라 표는
    # (종류, id) 로 찾는다 (`lower.NOTE_KINDS`) — `notes.docx` 는 각주와
    # 미주가 둘 다 id 1 이다
    marks: Dict[lower.NoteKey, Tuple[str, str]] = {}
    count = 0
    for part in doc.parts:
        if part.kind not in lower.NOTE_KINDS:
            continue
        for note in part.notes:
            body = " ".join(block.text.strip() for block in note.blocks
                            if isinstance(block, ir0.Paragraph)
                            and block.text.strip())
            if not body:
                continue        # 분리선·이어짐 알림 — 글자가 없다
            if part.kind == "footnotes":
                count += 1
                show = str(count)
            else:
                show = "e" + note.ident
            marks[(lower.NOTE_KINDS[part.kind], note.ident)] = (show, body)
    pen = lower._Pen(source, tables, marks, result.nodes, prefix=prefix,
                     numbers=labels.numbers, read=read)

    document = lower.lower(doc, result, pen)
    return Output(markdown=_write(document), media=tuple(pen.media),
                  folded=tuple(pen.folded))


def _sites(doc: ir0.Document):
    from .dla import walk
    return [(s.path, s.para) for s in walk.paragraphs(doc) + walk.parts(doc)]


def _table_sites(doc: ir0.Document):
    from .dla import walk
    return walk.tables(doc)
