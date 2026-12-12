# -*- coding: utf-8 -*-
"""Emitter — IR₁ 트리를 Markdown 으로. **폴드다.**

명세: `02_docs/spec/emitter.md`.

```text
render(n) = f(n.text, n.attrs, [render(c) for c in children(n)])
```

자식의 **렌더링 결과**는 조합한다. **다른 노드의 라벨이나 내용을 읽어 판단하지
않는다** — 형제를 보지 않고, 부모의 글자를 읽지 않는다. 판단에 필요한 맥락은
Materialize 가 `attrs` 로 실어 준다 (`emitter.md` §4).

## 자기 노드의 IR₀ 원문은 읽는다

`refined.Node` 는 `text` 만 담는다. 굵게·기울임·코드·링크는 IR₀ 의 인라인에
있으므로 `source[node.path]` 로 **자기 문단**을 읽는다. 이것은 `n.text` 의
확장이고 폴드를 벗어나지 않는다 — 다른 노드를 읽는 것이 아니다.

## 문서 수준 상태는 둘뿐이다

```text
미디어 번호   그림을 내보낸 순서대로 1씩 증가
각주 번호     각주 파트의 순서
```

둘 다 **노드를 읽지 않는다.** 세는 것뿐이다.

## IR₂ 를 거쳐 나간다 (D-122 · Q-90a · Q-90b · Q-90c)

`render` 는 ℓ(`lower.py`)로 IR₂ 를 만들고 E(`_write`)로 찍는다. E 는 노드
종류마다 규칙 하나이고 판단하지 않는다.

블록은 전부 ℓ 이 내린다 — 표 · 행 묶음 · 그림 묶음 · 차트까지 (Q-90c).
이 모듈에 남은 것은 E 와, ℓ 이 빌려 쓰는 **인라인 함수**(`_inline` ·
`_squeeze` · `_unmark` · `_lead_escape` · `_escape` · `_pictures` · `_attr`)와
세는 상태(`_Pen`)다. 인라인 함수는 Q-90d 에서 ℓ 로 간다.

제품이 부르지 않는 표 함수 셋(`_grid` · `_cell_paths` · `_order`)이 남아
있다 — Q-90c 전부터 부르는 곳이 없고, `_grid` 는 측정 도구가 부른다.
"""

from __future__ import annotations

import dataclasses
import os
import re
from typing import Dict, List, Tuple

from . import grid, ir0, ir2, omml
from .dla import refined
from .ir1 import tree

# **장식 아이콘을 제거하지 않는다.** 가를 선언 신호가 없다.
#
# 측정(2026-11-16): 제거 대상(20×20 · 16×16)과 유지 대상(48×48 · 300×8)을
# 가르는 선언이 하나도 없다.
#
#     wp:inline / wp:anchor   넷 다 inline
#     같은 문단에 글자          20×20 있음 · 16×16 있음 · **48×48 있음**
#     같은 미디어 반복 횟수      넷 다 1
#     docPr/@descr · @title   **문서 전체에서 0 건**
#
# "두 변 모두 40px 미만" 은 정답지에 맞춘 **수치 임계값**이고, 그것을 떠받칠
# 선언이 없다. 그래서 전부 내보내고 정답지와의 차이를 의도적 차이 목록에
# 등록한다 (`materialize.md` §3-0).

# 고정폭 글꼴 이름. **사전이고 판정이 아니다.**
#
# OOXML 에는 "이 글꼴은 고정폭이다" 라는 선언이 없다. 고정폭은 글꼴의 성질이고
# 문서의 성질이 아니므로, 이름으로 아는 것 말고는 길이 없다 — 수식 기호 표와
# 같은 종류의 사전이다. 실측: `L1_naive` 는 `Consolas`, `L1_spec02` 는
# `D2Coding` 을 쓰고 정답지가 둘 다 백틱으로 감싼다 (`:84` · `:18`).
MONO = frozenset((
    "consolas", "courier new", "courier", "menlo", "monaco", "d2coding",
    "nanumgothiccoding", "sourcecodepro", "source code pro", "dejavu sans mono",
    "lucida console", "sf mono", "roboto mono", "ibm plex mono", "fixedsys",
))

# 줄 머리에서 뜻을 가지는 글자. **줄 머리에서만** 피한다 — 넘치게 피하면
# 정답지와 어긋난다 (`L1_spec02:160` 의 `※` 는 그대로다).
# `N)` 도 `N.` 처럼 순서 목록 표지다 (D-143)
_LEAD = re.compile(r"^(\s*)([#>*+-]|\d+[.)])(\s)")


def _escape(text: str) -> str:
    out = text.replace("|", r"\|")
    return out


def _lead_escape(text: str) -> str:
    found = _LEAD.match(text)
    if not found:
        return text
    # `\` 는 표지의 **문장부호 앞**에 둔다 (F-81). CommonMark 는 ASCII
    # 문장부호만 이스케이프로 읽으므로 숫자 앞에 두면 `\` 가 글자로 남는다.
    # 표지는 문장부호로 끝난다 — `*` 처럼 하나뿐이면 그 앞이 곧 표지 앞이다
    mark = found.group(2)
    return "%s%s\\%s%s%s" % (found.group(1), mark[:-1], mark[-1],
                             found.group(3), text[found.end():])


@dataclasses.dataclass(frozen=True)
class Output:
    markdown: str = ""
    # (IR₀ 의 원본 경로, 내보낼 이름). 미디어를 쓰는 쪽이 이 짝을 쓴다
    media: Tuple[Tuple[str, str], ...] = ()
    # **h7 이상이 `######` 로 접힌 자리** (D-63 (a)② · D-85).
    # `(경로, 원래 수준)` 이고 문서 순서다. Markdown 에 `#` 이 여섯까지만
    # 있으므로 접는 것 자체는 피할 수 없다 — **조용히 접지 않는 것**이
    # 그 결정의 요구다
    folded: Tuple[Tuple[str, int], ...] = ()


class _Pen:
    """렌더링 상태. **세는 것**만 담는다."""

    def __init__(self, source, tables, footnotes, nodes=(),
                 prefix: str = "media", numbers=()):
        self.prefix = prefix            # 이미지 링크 접두사 (D-38)
        # 자동 번호의 글자 (S-2). `DN` 이 만든 라벨이고 **여기서 만들지
        # 않는다** — 표지를 두 곳에서 세면 한쪽만 고쳐진다
        self.numbers = {one.path: one for one in numbers}
        # h7 이상이 접힌 자리. `lower.heading` 한 곳에서만 적는다
        self.folded: List[Tuple[str, int]] = []
        self.source = source            # path → ir0.Paragraph
        self.node = {n.path: n for n in nodes}   # path → refined.Node
        self.tables = tables            # path → ir0.Table
        self.footnotes = footnotes      # ident → 글자
        self.media: List[Tuple[str, str]] = []
        self._seen: Dict[str, str] = {}
        # 각주 — 쓰인 순서와 이미 낸 것. **세는 것뿐**이고 노드를 읽지 않는다
        self.used: List[str] = []
        self.done: set = set()

    def number_of(self, path: str) -> str:
        """그 블록의 번호 글자. 없거나 **보이지 않는 번호**면 빈 값이다.

        글머리표는 빈 값을 돌려준다 — 제목 앞에 `•` 를 붙이지 않는다.
        목록 표지는 `lower.list_node` 와 `lower._cell_mark` 가 따로 읽는다.
        """
        one = self.numbers.get(path)
        if one is None or not one.text or one.fmt == "bullet":
            return ""
        return one.text

    def pending(self) -> List[str]:
        """아직 정의를 내지 않은 각주를 **쓰인 순서로** 꺼낸다."""
        out = [x for x in self.used if x not in self.done]
        self.done.update(out)
        return out

    def image(self, target: str) -> str:
        """미디어 이름을 **내보낸 순서로** 준다. 같은 그림은 같은 이름이다.

        접두사는 `render(prefix=...)` 가 준다 — `--media` 가 가리키는 자리를
        출력 `.md` 기준 상대 경로로 받는다 (D-38). 못박아 두면 `--media` 에
        다른 이름을 줬을 때 **링크가 깨진다.**
        """
        if target not in self._seen:
            ext = os.path.splitext(target)[1] or ".png"
            name = "%s/img%03d%s" % (self.prefix, len(self._seen) + 1, ext)
            self._seen[target] = name
            self.media.append((target, name))
        return self._seen[target]


def _bold(run: ir0.Run) -> bool:
    prop = run.props.get("rPr/b")
    if prop is not None:
        return prop.val not in ("0", "false")
    return bool(run.style.bold)


def _italic(run: ir0.Run) -> bool:
    prop = run.props.get("rPr/i")
    if prop is not None:
        return prop.val not in ("0", "false")
    return False


def _code(run: ir0.Run) -> bool:
    """코드 글꼴. `rStyle` 이 코드를 선언했거나 고정폭 글꼴이다."""
    key = (run.style.name or "").lower().replace(" ", "")
    if "code" in key or "sourcecode" in key or "verbatim" in key:
        return True
    font = run.props.get("rPr/rFonts")
    if font is None:
        return False
    return (font.get("ascii") or font.get("hAnsi") or "").lower() in MONO


_MARKED = re.compile(r"^(\*{1,3})(.+)\1$", re.S)


# 문자 정규화. **표기 대응이고 판정이 아니다.** 정답지가 ASCII 로 적는다 —
# `-0.03 %/°C`(`L1_naive:161`, 원문은 U+2212)와 `"모듈은…"`(`:151`, 원문은
# 둥근 따옴표).
NORMALIZE = {
    "\u2212": "-",      # 빼기 기호 → 하이픈
    "\u201c": '"', "\u201d": '"',
    "\u2018": "'", "\u2019": "'",
    "\u00a0": " ",      # 줄바꿈 없는 공백
}


def _normalize(text: str) -> str:
    for old, new in NORMALIZE.items():
        text = text.replace(old, new)
    return text


def _squeeze(text: str) -> str:
    """연속 공백을 한 칸으로. **탭이 만든 간격**을 접는다.

    근거: 정답지가 `문서번호: … | 개정: … | 작성일: …` 로 한 칸씩 띄운다
    (`L1_naive:12`). 원문은 탭 두 개로 띄워져 있다. 목록의
    `ECSS-E-ST-20C 전기·전자 시스템 설계`(`:45`)도 같다.
    """
    return re.sub(r"[ \t]{2,}", " ", _normalize(text)).strip()


def _unmark(text: str) -> str:
    """줄 전체를 감싼 강조를 **벗긴다.** 캡션과 머리행이 쓴다."""
    found = _MARKED.match(text.strip())
    return found.group(2).strip() if found else text.strip()


def _wrap(text: str, bold: bool, italic: bool, code: bool) -> str:
    if not text.strip():
        return text
    head = text[:len(text) - len(text.lstrip())]
    tail = text[len(text.rstrip()):]
    body = text.strip()
    if code:
        body = "`%s`" % body
    if bold:
        body = "**%s**" % body
    if italic:
        body = "*%s*" % body
    return head + body + tail


def _merge(items):
    """**같은 서식의 인접 런을 합친다.** 합치지 않으면 강조가 깨진다.

    런마다 따로 감싸면 `**1. **` + `**연구 배경**` 이 되어
    `**1. ****연구 배경**` 가 된다. 가운데 `****` 는 Markdown 에서 **빈
    강조**이고, 그 줄을 다시 벗기려 해도 겉의 한 쌍만 떨어져 `1. ****연구 배경`
    이 남는다.

    실측 `sample` 에서 다섯 자리가 그렇게 깨졌다 — `# 1.** **연구 배경` ·
    `# 2.** **연구** **목적` · `**Abstract** **:**` ·
    `단계****별 설계전략` · `**225g/45-Layer 점보** **페이스트리**`.

    Word 가 런을 쪼개는 이유는 맞춤법 검사·언어 표시 같은 **서식과 무관한**
    것이고, 쪼갠 자리가 뜻을 가지지 않는다. 합치는 것이 원문에 더 가깝다.

    런이 아닌 인라인은 그대로 흘려보낸다 — 순서를 지킨다.
    """
    out = []
    for item in items:
        if not isinstance(item, ir0.Run):
            out.append(item)
            continue
        if not item.text:
            continue
        here = (_bold(item), _italic(item), _code(item))
        if out and isinstance(out[-1], tuple) and out[-1][1:] == here:
            text, *rest = out[-1]
            out[-1] = (text + item.text, *rest)
        else:
            out.append((item.text, *here))
    return out


# OLE 개체의 자리 표시. **내용이 아니라 자리와 종류를 알린다** (D-83).
# 표기를 상수로 둔다 — 두 곳에서 조립하면 한쪽만 고쳐진다
EMBED_MARK = "**[개체: %s]**"


def _embed_mark(item: ir0.Embed) -> str:
    """OLE 개체 표시. 종류(ProgID)와 **포함/연결**을 구분해 적는다.

    연결 개체는 묶음 안에 데이터가 **아예 없다.** 그래서 바깥 경로를
    함께 적는다 — 그것이 그 개체에 대해 묶음이 가진 정보의 전부다.
    실측 324경로에서 `Link` 는 0 건이나 분기를 빼지 않는다 (D-79).

    `ProgID` 가 비면 종류를 모르는 개체다. 그래도 **자리는 남긴다** —
    지우면 개체가 있었다는 사실이 조용히 사라진다 (F-4 와 같은 논리).
    """
    what = item.prog_id or "종류 미상"
    if item.kind == "Link" or item.external:
        where = item.target or "경로 미상"
        return EMBED_MARK % ("%s · 연결 → %s" % (what, where))
    return EMBED_MARK % ("%s · 포함" % what)


def _inline(items, pen: _Pen, inside_table: bool) -> str:
    """인라인 열을 Markdown 으로. **글자를 버리지 않는다.**"""
    out: List[str] = []
    for item in _merge(items):
        if isinstance(item, tuple):
            text, bold, italic, code = item
            if inside_table:
                text = _escape(text)
            out.append(_wrap(text, bold, italic, code))
        elif isinstance(item, ir0.Hyperlink):
            body = _inline(item.children, pen, inside_table)
            url = item.url or ("#" + item.anchor if item.anchor else "")
            out.append("[%s](%s)" % (body.strip(), url) if url else body)
        elif isinstance(item, ir0.Math):
            tex = omml.to_latex(item.xml)
            if tex:
                # **인라인 수식 뒤에 공백을 둔다.** 정답지가
                # `$\tau = R C$ 는 시정수이다`(`L2_math:148`) ·
                # `$A = …$ 로 계산하며`(`L2_complex:89`)로 적는다. 붙여 쓰면
                # 조사가 수식에 달라붙어 읽기도 나쁘고 토큰도 섞인다
                out.append("$$%s$$" % tex if item.display
                           else "$%s$ " % tex)
        elif isinstance(item, ir0.Embed):
            out.append(_embed_mark(item))
        elif isinstance(item, ir0.Break):
            if item.kind != "page":
                out.append("<br>" if inside_table else "\n")
        elif isinstance(item, ir0.Tab):
            # 정답지는 탭을 **한 칸**으로 접는다
            # (`L1_naive:12` 의 `… | 개정: …`)
            if out and not out[-1].endswith(" "):
                out.append(" ")
        elif isinstance(item, ir0.FootnoteRef):
            mark = pen.footnotes.get(item.ident)
            if mark:
                # **쓰인 것은 `w:id` 로 적는다** (D-62). 전에는 보이는
                # 번호를 적었는데, 짝짓기를 id 로 바꾸자 둘이 갈려 정의
                # 하나가 사라졌다 — 실측 `finance_019` 에서 50 → 49
                out.append("[^%s]" % mark[0])
                if item.ident not in pen.used:
                    pen.used.append(item.ident)
        elif isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph):
                    out.append(_inline(block.inlines, pen, inside_table))
    return "".join(out)


def _pictures(para: ir0.Paragraph):
    """그림·차트. **크기로 걸러내지 않는다** (머리말 참조).

    `target` 이 빈 `Drawing` 은 **미디어가 아니다.** `rid` 자체가 없는 도형
    (선·화살표 등)이고 꺼낼 바이트가 없다. 내보내면 **없는 파일을 가리키는
    링크**가 생긴다 — 실측 `sample body[4]` 가 655×0 px 앵커 선 도형이고
    `![](media/img001.png)` 를 냈는데 파일이 없었다.

    `ir0.Drawing` 이 `rid` 와 `target` 을 따로 두는 이유가 여기서 값을 낸다 —
    조회 실패를 알 수 있다.
    """
    out = []
    for item in para.inlines:
        if isinstance(item, ir0.Chart):
            out.append(item)
        elif isinstance(item, ir0.Drawing) and item.target:
            out.append(item)
    return out


def _attr(node: refined.Node, name: str, fallback: str = "") -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return fallback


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
    건너뛰고, 끝의 빈 줄은 지운다.
    """
    out = _frontmatter(document.front) + [""]
    for block in document.blocks:
        text = _BLOCK[type(block)](block)
        if not text.strip():
            continue
        out.append(text)
        out.append("")
    while out and not out[-1].strip():
        out.pop()
    return "\n".join(out) + "\n"


def _frontmatter(front: ir2.Front) -> List[str]:
    """YAML frontmatter. **두 열만 낸다** (`emitter.md` §3 Q1)."""
    def quote(value: str) -> str:
        return '"%s"' % value if re.search(r'[:#"]', value) else value

    out = ["---", "source_file: %s" % quote(front.source_file)]
    if front.doc_title:
        out.append("doc_title: %s" % quote(front.doc_title))
    out.append("---")
    return out


def _inlines(items) -> str:
    """인라인 열 — 종류마다 규칙 하나를 차례로 잇는다."""
    return "".join(_INLINE[type(item)](item) for item in items)


def _page(node: ir2.PageMark) -> str:
    """쪽 표식. 한 쪽이면 `[Page_n]`, 걸쳤으면 `[Page_a-b]`."""
    if node.first == node.last:
        return "[Page_%d]" % node.first
    return "[Page_%d-%d]" % (node.first, node.last)


def _quote(node: ir2.BlockQuote) -> str:
    """인용 — 담은 블록을 찍고 **줄마다** `> ` 를 붙인다."""
    inner = "\n\n".join(_BLOCK[type(block)](block) for block in node.blocks)
    return "\n".join("> " + line for line in inner.split("\n"))


def _list_lines(node: ir2.List, pad: str) -> List[str]:
    """목록의 줄. `pad` 는 바깥 항목들의 표지 폭을 더한 들여쓰기다.

    줄 하나가 블록 하나다. 블록 **안**의 줄바꿈 뒤는 들여 쓰지 않는다 —
    지금 출력의 꼴이다. 항목 아닌 둘은 지금 꼴 그대로 찍는다 — 목록 안의
    목록 아닌 묶음이 낸 블록은 들여 쓰지 않고, `UnloweredNest` 는 제 폭만큼
    들여 쓴다.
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
    """
    width = " " * len(item.marker + " ")
    out: List[str] = []
    for index, block in enumerate(item.blocks):
        if isinstance(block, ir2.List):
            out.extend(_list_lines(block, pad + width))
        elif index == 0:
            out.append("%s%s %s" % (pad, item.marker,
                                    _BLOCK[type(block)](block)))
        else:
            out.append(pad + width + _BLOCK[type(block)](block))
    return out


def _pipe_row(row: ir2.Row) -> str:
    """표의 한 행 — 칸을 ` | ` 로 잇고 양끝에 `| ` · ` |` 를 붙인다."""
    return "| %s |" % " | ".join(_inlines(cell.inlines) for cell in row.cells)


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
    ir2.FootnoteDef: lambda node: "[^%s]: %s" % (node.label, node.text),
    ir2.PageMark: _page,
    ir2.Heading: lambda node: "%s %s" % ("#" * node.level,
                                         _inlines(node.inlines)),
    ir2.Paragraph: lambda node: _inlines(node.inlines),
    ir2.MathBlock: lambda node: "$$%s \\tag{%s}$$" % (node.tex, node.tag),
    ir2.BlockQuote: _quote,
    ir2.List: lambda node: "\n".join(_list_lines(node, "")),
    ir2.Table: _pipe_table,
    ir2.UnloweredGlue: lambda node: "\n\n".join(
        _BLOCK[type(block)](block) for block in node.blocks),
}

# 인라인 노드를 찍는 규칙 — 블록과 같은 원칙이다
_INLINE = {
    ir2.UnloweredInline: lambda node: node.text,
    ir2.Strong: lambda node: "**%s**" % _inlines(node.inlines),
    ir2.Emph: lambda node: "*%s*" % _inlines(node.inlines),
    ir2.Image: lambda node: "![%s](%s)" % (node.alt, node.url),
}


def render(doc: ir0.Document, labels, result,
           prefix: str = "media") -> Output:
    """IR₁ 트리를 Markdown 으로 — **ℓ 로 IR₂ 를 만들고 E 로 찍는다** (D-122).

    `prefix` 는 이미지 링크의 접두사다 (D-38). 기본값이 `media` 이므로
    `render(doc, labels, result)` 를 그대로 부르는 쪽은 전과 같다.
    """
    # **함수 안에서 가져온다.** `lower` 가 이 모듈의 인라인 함수와 `_Pen` 을
    # 빌려 쓰므로 모듈 수준에서 가져오면 순환이다. 빌림은 Q-90d 에서 끝난다
    from . import lower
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
    marks: Dict[str, Tuple[str, str]] = {}
    count = 0
    for part in doc.parts:
        if part.kind != "footnotes":
            continue
        for note in part.notes:
            body = " ".join(block.text.strip() for block in note.blocks
                            if isinstance(block, ir0.Paragraph)
                            and block.text.strip())
            if not body:
                continue        # 분리선·이어짐 알림 — 글자가 없다
            count += 1
            marks[note.ident] = (str(count), body)
    pen = _Pen(source, tables, marks, result.nodes, prefix=prefix,
               numbers=labels.numbers)

    document = lower.lower(doc, result, pen)
    return Output(markdown=_write(document), media=tuple(pen.media),
                  folded=tuple(pen.folded))


def _sites(doc: ir0.Document):
    from .dla import walk
    return [(s.path, s.para) for s in walk.paragraphs(doc) + walk.parts(doc)]


def _table_sites(doc: ir0.Document):
    from .dla import walk
    return walk.tables(doc)
