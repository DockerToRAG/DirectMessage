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

## IR₂ 를 거쳐 나간다 (D-122 · Q-90a)

`render` 는 ℓ(`lower.py`)로 IR₂ 를 만들고 E(`_write`)로 찍는다. E 는 노드
종류마다 규칙 하나이고 판단하지 않는다. 이 모듈의 블록 함수(`_group`·
`_paragraph` 와 그 아래)는 **ℓ 이 빌려 쓰는 중**이다 — 그 문자열이 IR₂ 에서
`Unlowered` 로 흐르고, 판단이 ℓ 로 옮겨 가면(Q-90b·Q-90c) 여기서 없어진다.
"""

from __future__ import annotations

import dataclasses
import os
import re
from typing import Dict, List, Optional, Tuple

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
_LEAD = re.compile(r"^(\s*)([#>*+-]|\d+\.)(\s)")


def _escape(text: str) -> str:
    out = text.replace("|", r"\|")
    return out


def _lead_escape(text: str) -> str:
    found = _LEAD.match(text)
    if not found:
        return text
    return "%s\\%s%s%s" % (found.group(1), found.group(2), found.group(3),
                           text[found.end():])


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
        # h7 이상이 접힌 자리. `_heading_line` 한 곳에서만 적는다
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
        목록 표지는 `_list` 가 따로 읽는다.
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


def _heading_line(node: refined.Node, body: str,
                  number: str = "", pen: Optional["_Pen"] = None) -> str:
    """제목 한 줄. **`#` 의 개수를 내는 자리는 여기 하나다.**

    `_paragraph` 와 `_data_table`(꺼낸 전폭 행 · F-30)이 함께 쓴다. 두 곳이
    따로 세면 한쪽만 고쳐질 수 있다 — F-30 이 바로 그 꼴이었다.

    수준이 6 을 넘으면 `######` 로 접힌다. Markdown 에 `#` 이 여섯까지만
    있으므로 접는 것 자체는 피할 수 없다. D-63 (a)② 가 요구한 것은
    **조용히 접지 않는 것**이므로 `pen.folded` 에 적는다 (D-85) — 적는
    자리도 여기 하나다.
    """
    raw = 1
    try:
        raw = int(node.detail or 1)
    except ValueError:
        raw = 1
    level = max(1, min(6, raw))
    if pen is not None and raw > 6:
        pen.folded.append((node.path, raw))
    # **번호가 있으면 앞에 붙인다** (S-2). `1.1.2 측정 방법` 처럼 번호가
    # 제목의 일부로 읽히게 한다 — 번호는 꾸밈이 아니라 내용이다
    if number:
        body = "%s %s" % (number, body)
    return "%s %s" % ("#" * level, body)


def _attr(node: refined.Node, name: str, fallback: str = "") -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return fallback


def _chart_table(chart: ir0.Chart) -> List[str]:
    """차트 캐시를 표로. **정답지가 없다** (`emitter.md` §3 Q4)."""
    out = []
    title = (chart.title or "").strip()
    out.append("**[차트] %s**" % title if title else "**[차트]**")
    if not chart.series:
        return out
    cats = []
    for one in chart.series:
        if one.cat is not None and one.cat.points:
            cats = [str(p.value) for p in one.cat.points]
            break
    names = [(s.name or "계열%d" % (n + 1)) for n, s in
             enumerate(chart.series)]
    out.append("")
    out.append("| 범주 | %s |" % " | ".join(_escape(x) for x in names))
    out.append("| --- | %s |" % " | ".join("---" for _ in names))
    depth = max([len(cats)] + [len(s.val.points) if s.val else 0
                               for s in chart.series])
    for index in range(depth):
        row = [cats[index] if index < len(cats) else ""]
        for one in chart.series:
            points = one.val.points if one.val else ()
            row.append(str(points[index].value) if index < len(points) else "")
        out.append("| %s |" % " | ".join(_escape(x) for x in row))
    return out


def _paragraph(node: refined.Node, pen: _Pen, indent: str = "",
               lead: bool = True, mark: bool = True) -> List[str]:
    """문단 하나 — **쪽 표식을 앞에 붙인다.**

    표식을 여기 한 자리에서 내는 이유: `_emit_paragraph` 에 `return` 이
    여럿이라 각각에 붙이면 하나를 빠뜨린다 (실측으로 겪었다). 얇은
    감싸개가 그 실수를 없앤다.

    `mark=False` 면 **내지 않는다** — 목록 항목이나 행 묶음 **안**이라서
    표식이 그 항목의 글자 자리를 차지한다. 실측으로 `- [Page_1]\n
    Unchecked` 가 나왔다. 그 두 자리는 묶음 쪽에서 미리 낸다.
    """
    ahead = _page_mark(node) if mark and lead and not indent else []
    return ahead + _emit_paragraph(node, pen, indent, lead)


def _emit_paragraph(node: refined.Node, pen: _Pen, indent: str = "",
                    lead: bool = True) -> List[str]:
    """문단 하나. 그림과 글자가 함께면 **두 블록**으로 낸다 (§2-16).

    `lead=False` 는 **이 블록이 줄 머리에 놓이지 않는다**는 뜻이다. 줄 머리
    escape 를 건너뛴다 — 행 묶음(D-18)이 뒷칸을 이어 붙일 때 `2026. 01` 이
    `\2026. 01` 로 나오는 것을 막는다. 부르는 쪽이 자리를 알고, 문단은 자기
    글자만 본다.
    """
    para = pen.source.get(node.path)
    if para is None:
        return []

    def _lead(text: str) -> str:
        return _lead_escape(text) if lead else text
    body = _squeeze(_inline(para.inlines, pen, False))
    shots = _pictures(para)
    alt = _attr(node, "alt")
    pointer = _attr(node, "ref_label")
    if pointer:
        body = ("%s (중첩 표 %s 참조)" % (body, pointer)).strip()

    blocks: List[str] = []
    if node.tag == "caption":
        if body:
            # **겹치지 않는다.** 캡션 문단은 Word 에서 이미 굵은 경우가 많고
            # 그대로 감싸면 `****…****` 가 된다. 정답지는 표 캡션을 굵게 한
            # 번, 그림 캡션을 기울임 한 번만 쓴다 (`L1_naive:32 · 57`)
            mark = "**%s**" if node.detail == "table" else "*%s*"
            blocks.append(mark % _unmark(body))
        return [indent + x for x in blocks]

    if node.tag == "heading":
        # **구조적 굵게를 벗긴다.** `#` 가 이미 제목을 말한다. 정답지도
        # `#### 4.2.1 시험 장비` 로 적는다 (`L1_spec02:123`, 원문은 굵다)
        return ([_heading_line(node, _unmark(body),
                              pen.number_of(node.path), pen)]
                if body else [])

    # **떠 있지 않은 그림은 글자와 한 줄에 둔다.** 정답지가
    # `![](media/img005.png) 공기 누설 시험기 …` 로 적는다
    # (`L1_spec02:125`). 인라인 그림은 글 흐름 **안**에 있다는 선언이므로
    # 블록으로 떼면 그 선언을 버리는 것이다
    if (body and shots and not _attr(node, "anchor")
            and all(isinstance(x, ir0.Drawing) and not x.anchored
                    for x in shots)):
        head = " ".join("![%s](%s)" % (alt, pen.image(x.target))
                        for x in shots)
        # **줄 머리 escape 를 걸지 않는다.** 글자가 그림 뒤에 오므로 줄
        # 머리가 아니다 — 목록 표지로 읽힐 자리가 아닌데 피하면 `\1. ` 이
        # 출력에 남는다 (D-05 의 위치 문맥). 코퍼스에서 이 분기는 아직
        # 실행되지 않았고, 그래서 **고쳐도 출력이 바뀌지 않는다** (실측)
        return [("%s %s" % (head, body)).strip()]

    tagged = _tagged(para, pen)
    if tagged:
        return [tagged]

    pieces = []
    for shot in shots:
        if isinstance(shot, ir0.Chart):
            pieces.append("\n".join(_chart_table(shot)))
        else:
            pieces.append("![%s](%s)" % (alt, pen.image(shot.target)))
    # `anchor = after_text` 면 글자가 먼저다. 그 밖은 IR₀ 순서를 따른다
    if body and pieces:
        if _attr(node, "anchor") == "after_text":
            blocks.extend([_lead(body)] + pieces)
        else:
            blocks.extend(pieces + [_lead(body)])
    elif pieces:
        blocks.extend(pieces)
    elif body:
        blocks.append(_lead(body))
    if node.tag == "quote":
        # **인용은 서식이다.** 구조를 바꾸지 않는다 — 줄 머리에 `> ` 를 붙일
        # 뿐이고 블록의 자리는 그대로다. 근거: `L1_spec02:29 · 121` ·
        # `L1_naive:151`. 라벨은 DQ 가 붙였다
        # **줄 전체를 감싼 강조를 벗긴다.** `> ` 가 이미 인용을 말한다.
        # 정답지도 `> "모듈은…"` 으로 적는다 (`L1_naive:151`, 원문은 기울임).
        # 제목과 머리행에서 쓴 것과 같은 규칙이다
        blocks = ["\n".join("> " + line
                            for line in _unmark(x).split("\n"))
                  for x in blocks]
    return [indent + x if indent else x for x in blocks]


_TAG = re.compile(r"^\((\d+)\)$")


def _tagged(para: ir0.Paragraph, pen: _Pen) -> str:
    """수식 **하나와 식 번호**뿐인 문단 → `$$… \tag{N}$$`.

    근거: 정답지가 `$$\sigma = \frac{F}{A} \tag{1}$$` 로 적는다
    (`L2_math:132`). 원문은 인라인 수식 + 탭 + `(1)` 이고, 번호를 버리면
    식을 참조할 수 없다.

    **글자 모양으로 판정하지 않는다** — 문단의 **구성**을 본다. 수식 하나,
    괄호 안 숫자 하나, 그 밖에는 빈 런과 탭뿐이어야 한다.
    """
    maths = [x for x in para.inlines if isinstance(x, ir0.Math)]
    if len(maths) != 1:
        return ""
    rest = []
    for item in para.inlines:
        if isinstance(item, (ir0.Math, ir0.Tab)):
            continue
        if isinstance(item, ir0.Run):
            if item.text.strip():
                rest.append(item.text.strip())
            continue
        return ""                      # 그림·링크 등이 섞였다
    if len(rest) != 1:
        return ""
    found = _TAG.match(rest[0])
    if not found:
        return ""
    tex = omml.to_latex(maths[0].xml)
    return "$$%s \\tag{%s}$$" % (tex, found.group(1)) if tex else ""


def _cell_mark(path: str, pen: _Pen) -> str:
    """칸 안 목록의 표지. **본문 `_list` 와 같은 규칙이다** (D-77).

    번호는 `DN` 이 계산한 글자를 그대로 쓰고 글머리표는 `-` 다. 표지를
    두 곳에서 세지 않는다 — 한쪽만 고쳐지는 사고를 막는다.

    **GFM 표 칸에는 중첩 목록이 없다.** 칸 안 문단은 `<br>` 로 이어지므로
    들여쓰기가 계층으로 읽히지 않는다. 그래서 들여쓰지 않고, 계층은
    **번호 글자**가 들고 간다 (`1.` → `가.` → `(3)`).

    글머리표는 수준이 달라도 `-` 라서 **깊이를 잃는다.** 실측 **16문단 ·
    2문서**이고 **16개 전부 원문의 `lvlText` 가 상위 수준과 달랐다**
    (`•` 밑의 `o`). 정보가 있었는데 버리는 몫이라 `emitter.md` §3 Q2 와
    `DEFECTS.md` F-35 에 적었다. 본문과 표기를 갈라 `•` 를 내는 쪽은
    택하지 않았다 — 같은 목록이 표 안팎에서 달리 보인다.
    """
    one = pen.numbers.get(path)
    if one is None or not one.text:
        return ""
    return "-" if one.fmt == "bullet" else one.text


def _cell_text(paths, pen: _Pen) -> str:
    """셀 하나. 여러 문단은 `<br>` 로 잇는다 (`emitter.md` §3 Q2)."""
    out = []
    for path in paths:
        para = pen.source.get(path)
        if para is None:
            continue
        body = _squeeze(_inline(para.inlines, pen, True))
        mark = _cell_mark(path, pen)
        if mark and body:
            body = "%s %s" % (mark, body)
        # **셀 안에서도 참조를 낸다.** 중첩 표를 꺼낸 자리가 바로 셀이다 —
        # 여기서 빼면 `(중첩 표 6-1 참조)` 가 사라진다 (`L2_complex:195`)
        node = pen.node.get(path)
        pointer = _attr(node, "ref_label") if node is not None else ""
        if pointer:
            body = ("%s (중첩 표 %s 참조)" % (body, pointer)).strip()
        for shot in _pictures(para):
            if isinstance(shot, ir0.Chart):
                body = (body + " **[차트]**").strip()
            else:
                body = (body + " ![](%s)" % pen.image(shot.target)).strip()
        if body:
            out.append(body)
    return "<br>".join(out)


def _page_mark(node) -> List[str]:
    """`[Page_n]` · 걸친 블록은 `[Page_a-b]` 한 블록. **자신의 속성만 본다.**

    `page` 속성은 Materialize 가 **쪽을 여는 블록에만** 실었다 (D-35).
    그래서 "속성이 있으면 낸다" 로 끝나고 이웃 노드를 견주지 않는다 —
    D-05 의 폴드 원칙이다.

    **두 쪽 이상에 걸친 블록은 범위로 낸다** (D-35 보강 · 사용자 결정
    2026-12-09). 그 범위가 `page_span` 이고 시작은 `page` 와 같다
    (`dla/pages.py` 가 `span=(page, 끝)` 으로 만든다). 범위를 내면 블록
    **안에서만** 지나간 쪽이 출력에 남는다 — 전에는 번호가 건너뛴 자리로만
    보였다.

    `page` 가 없으면 **내지 않는다.** `page_span` 만 있는 블록은 쪽이 오르지
    않은 블록이고, 그 쪽의 표식은 그 쪽을 연 앞 블록이 이미 냈다 — 여기서
    내면 같은 쪽이 두 번 나간다.

    블록 하나로 내므로 `render` 가 앞뒤에 빈 줄을 넣는다. 셀 안 문단에는
    이 속성이 붙지 않으므로(경로가 `body[N]` 뿐이다) 표 안에서는 나오지
    않는다.
    """
    page = _attr(node, "page") if node is not None else ""
    if not page:
        return []
    return ["[Page_%s]" % (_attr(node, "page_span") or page)]


def _grid(table: ir0.Table):
    """병합을 푼 격자. **논리 열 기준으로** 값을 반복한다 (D-39).

    폭과 되풀이 횟수를 `grid.layout` 하나에서 받는다. 전에는 격자 열 수
    (`max_r(Σ gridSpan)`)로 잡아, 다른 행이 격자를 쪼개서 생긴 `gridSpan`
    까지 병합으로 읽었다 (**F-23** · 1,789셀 중 180셀 · 6,919자).
    """
    return [list(line) for line in grid.layout(table)]


def _centered(table: ir0.Table, column: int, grid) -> bool:
    """그 열의 **모든 셀**이 `jc=center` 를 선언했는가 (`emitter.md` §2-5)."""
    seen = False
    for row in grid:
        cell = row[column] if column < len(row) else None
        if cell is None:
            continue
        for block in cell.blocks:
            if not isinstance(block, ir0.Paragraph) or not block.text.strip():
                continue
            prop = block.props.get("pPr/jc")
            if prop is None or prop.val != "center":
                return False
            seen = True
    return seen


def _plain(rows: List[List[str]], width: int) -> None:
    """**구조로 쓰인 굵게를 벗긴다.** 머리 행과 머리 열이다.

    근거: 정답지가 `| 약어 | 정의 |`(`L1_naive:34`)와
    `| 피스톤 면적 (cm²) | 8.04 | …`(`L2_complex:66`)로 적는다. 원문은 둘 다
    굵다 — 머리행이고 머리열이라서 굵게 한 것이다.

    **균일할 때만 벗긴다.** 한 행·열의 글자 있는 칸이 전부 감싸여 있으면 그
    굵게는 구조를 말한 것이고, GFM 에서는 머리행 문법과 열 위치가 이미 그것을
    말한다. 균일하지 않으면 **뜻이 있는 강조**이므로 그대로 둔다.
    """
    def marked(cell: str) -> bool:
        return bool(_MARKED.match(cell.strip()))

    def filled(cell: str) -> bool:
        return bool(cell.strip())

    # **모든 행**에 적용한다. 머리행이 둘인 표가 있다 — `L2_complex` 의
    # `표 1` 은 `vMerge` 로 0·1 행이 함께 머리글이고 정답지가 둘 다 벗긴다
    # (`:50 · 52`)
    for index, row in enumerate(rows):
        if any(filled(c) for c in row) \
                and all(marked(c) for c in row if filled(c)):
            rows[index] = [_unmark(c) if filled(c) else c for c in row]
    for column in range(width):
        here = [row[column] for row in rows if column < len(row)]
        if not any(filled(c) for c in here):
            continue
        if all(marked(c) for c in here if filled(c)):
            for row in rows:
                if column < len(row) and filled(row[column]):
                    row[column] = _unmark(row[column])


def _cell_paths(members, owner: str) -> Dict[str, List[str]]:
    found: Dict[str, List[str]] = {}
    for item in members:
        if isinstance(item, tree.Group):
            for node in item.nodes():
                found.setdefault(node.parent, []).append(node.path)
        elif item.path != owner:
            found.setdefault(item.parent, []).append(item.path)
    return found


def _r1(node) -> Dict[str, str]:
    """표 노드가 실은 R1 조각 계획 (D-42). **Materialize 가 만든 맥락이다.**

    Emit 은 이웃을 보지 않는다 — 자기 노드의 `attrs` 만 읽는다 (D-05).
    """
    if node is None:
        return {}
    return {key: value for key, value in node.attrs
            if key.startswith("r1_")}


def _marks(plan: Dict[str, str], key: str) -> List[int]:
    got = plan.get(key, "")
    return [int(x) for x in got.split(",") if x]


def _segment(table: ir0.Table, rows: List[int], head: List[int],
             once: set, pen: _Pen, owner: str,
             head_src: str = "") -> List[str]:
    """행 부분집합을 GFM 표 하나로. `head` 는 **앞에 붙일** 행이다.

    논리 열을 **이 조각만으로** 다시 잡는다 (D-42 규칙 5). 붙일 머리 행도
    같이 넘겨 경계가 `𝔅` 에 들어가게 한다 — 안 넘기면 머리 칸이 조각의
    열에 놓이지 않는다.
    """
    order = list(head) + list(rows)
    if not order:
        return []
    shape = grid.layout(table, order)
    if not shape or not shape[0]:
        return []
    width = len(shape[0])
    lines = []
    for place, line in zip(order, shape):
        cells = []
        for column in range(width):
            cell = line[column] if column < len(line) else None
            paths = (_cell_index(table, cell, owner)
                     if cell is not None else [])
            cells.append(_cell_text(paths, pen) if paths else "")
        if place in once:
            # 자르지 않은 전폭 행 — **글자를 한 번만** 낸다 (규칙 3 · F-21).
            #
            # 남기는 자리는 **그 행이 실제로 가진 첫 칸**이다. 0열로 고정
            # 하면 `gridBefore` 로 앞쪽이 행 밖(`·`)인 전폭 행에서 0열이
            # 비어 있어 글자가 **어느 칸에도** 남지 않는다 — 전폭 판정이
            # 행 밖 칸을 고려하므로(D-50) 전폭 행의 칸이 0열에서 시작한다는
            # 보장이 없다. 꺼내는 쪽(`_data_table`)도 격자 0열이 아니라 그
            # 행이 선언한 첫 칸을 읽는다
            at = next((column for column in range(width)
                       if column < len(line) and line[column] is not None),
                      0)
            cells = [cells[column] if column == at else ""
                     for column in range(width)]
        lines.append(cells)
    _plain(lines, width)
    # **한 행뿐이면 머리 근거를 본다** (D-92 · 사용자 결정 2026-12-04).
    #
    #     근거 있다  `tblHeader` 또는 표 스타일 조건부의 머리 서식
    #                → 그 행을 **머리 행**으로 둔다 (지금 모양 그대로)
    #     근거 없다  → **빈 머리 행 + 데이터 행**. GFM 은 첫 행이
    #                머리글이라 그대로 내면 머리만 있고 데이터가 없다
    #
    # **가장자리 떼기 뒤에 1행이 된 표도 여기 온다** — `_data_table` 이
    # 조각마다 `_segment` 를 부르므로 조각이 1행이면 같은 규칙이 걸린다.
    # 근거는 DLA 가 판정해 attrs 로 보냈다 (D-05) — 여기서 테두리 층을
    # 다시 합성하지 않는다
    if len(lines) == 1 and not head_src:
        lines.insert(0, ["" for _ in range(width)])
    out = ["| %s |" % " | ".join(lines[0])]
    out.append("| %s |" % " | ".join(
        ":---:" if _centered(table, c, shape) else "---"
        for c in range(width)))
    out.extend("| %s |" % " | ".join(row) for row in lines[1:])
    # **한 블록이다.** 줄 사이에 빈 줄이 들어가면 GFM 표가 끊긴다
    return ["\n".join(out)]


def _data_table(group: tree.Group, pen: _Pen) -> List[str]:
    """데이터 표. **맨 앞·맨 뒤의 전폭 행만 문단으로 꺼낸다** (D-48).

    사이에서는 자르지 않으므로 표가 **하나로** 남는다. 조각 단위 계산도
    사라져 논리 열은 다시 표 단위다 (A-1 · D-39).
    """
    table = pen.tables.get(group.head)
    if table is None:
        return []
    node = pen.node.get(group.head)
    said = _attr(node, "head_src")
    plan = _r1(node)
    if not plan:
        return _segment(table, list(range(len(table.rows))), [], set(),
                        pen, group.head, said)

    once = set(_marks(plan, "r1_keep"))
    stop = set(_marks(plan, "r1_cut")) | set(_marks(plan, "r1_drop"))
    drop = set(_marks(plan, "r1_drop"))

    out: List[str] = []
    run: List[int] = []
    for index in range(len(table.rows)):
        if index not in stop:
            run.append(index)
            continue
        if run:
            out.extend(_segment(table, run, [], once, pen, group.head,
                                said))
            run = []
        if index in drop:
            continue
        # 꺼낸 전폭 행 — **평문으로** 낸다. 셀 글자 렌더링을 그대로 쓰므로
        # 글자가 바이트로 같고 자리만 표 밖이다.
        #
        # **선언된 제목이면 `#` 을 붙인다** (F-30 · D-74). 전에는 평문만
        # 냈으므로 표 안에서 선언한 제목이 출력에서 사라졌다 — 실측 5개 ·
        # 2문서. 꺼낸 행은 표 밖의 블록이 되므로 제목 자리로 맞다
        cell = table.rows[index].cells[0] if table.rows[index].cells else None
        if cell is None:
            continue
        paths = _cell_index(table, cell, group.head)
        got = _cell_text(paths, pen)
        if got.strip():
            # **칸에 문단이 하나일 때만** 제목으로 낸다. 여럿이면 `got` 이
            # `<br>` 로 이어진 글자이고 `#` 이 그 전부를 덮는다. 실측:
            # 꺼낸 행 105개 중 제목은 5개이고 **전부 문단 하나**다 (여럿은
            # 0건) — 0건이라는 사실과 규칙이 성립한다는 사실은 다르다
            first = pen.node.get(paths[0]) if len(paths) == 1 else None
            out.append(_heading_line(first, _unmark(got.strip()),
                                     pen.number_of(first.path), pen)
                       if first is not None and first.tag == "heading"
                       else got.strip())
    if run:
        out.extend(_segment(table, run, [], once, pen, group.head, said))
    return out


_INDEX: Dict[int, List[str]] = {}


def _cell_index(table: ir0.Table, cell: ir0.Cell, head: str) -> List[str]:
    """셀 하나가 담은 문단의 경로. **IR₀ 격자에서 유도한다.**"""
    key = id(cell)
    if key in _INDEX:
        return _INDEX[key]
    for r, row in enumerate(table.rows):
        for c, one in enumerate(row.cells):
            paths = []
            for index, block in enumerate(one.blocks):
                if isinstance(block, ir0.Paragraph):
                    paths.append("%s.r%dc%d[%d]" % (head, r, c, index))
            _INDEX[id(one)] = paths
    return _INDEX.get(key, [])


_CELL = re.compile(r"^\.r(\d+)c(\d+)")


def _row_pipe(group: tree.Group, pen: _Pen, depth: int) -> List[str]:
    """퇴화 표의 한 행 — **칸마다 블록이 하나뿐이면** `' | '` 로 잇는다 (D-73).

    ## 칸을 경로로 다시 잡는다

    트리에 "칸" 묶음이 **없다** — `ir1/tree.py` 가 `cells[owner]` 에 셀의
    블록을 평평하게 쌓으므로 한 칸의 문단 둘이 **member 둘**로 보인다.
    그대로 세면 "칸마다 블록 하나" 를 **같은 칸의 문단 둘**로 오인한다
    (실측 `331965935cf7 body[1] r0` — `r0c0` 의 문단 2개를 칸 2개로 셌다).
    그래서 경로의 `cM` 로 칸을 다시 묶는다.

    ## 기본 인자로 한 번만 렌더한다

    `key_value` 가 쓰는 `mark=False` 를 따르면 **쪽 표식이 사라진다.** 안
    이을 때 바이트가 같아야 하므로(퇴화 표의 지금 출력이 칸 순서대로다)
    기본 인자로 렌더하고, 쪽 표식은 이은 줄 **앞**에 따로 낸다.
    """
    owner = group.head.rsplit(".r", 1)[0]
    order: List[str] = []
    bag: Dict[str, List[str]] = {}
    flat: List[str] = []
    marks: List[str] = []
    for item in group.members:
        path = item.head if isinstance(item, tree.Group) else item.path
        found = _CELL.match(path[len(owner):]) if path.startswith(owner) else None
        key = found.group(2) if found else "?"
        got = (_group(item, pen, depth) if isinstance(item, tree.Group)
               else _paragraph(item, pen))
        flat.extend(got)
        if key not in bag:
            order.append(key)
            bag[key] = []
        for line in got:
            if not line.strip():
                continue
            (marks if line.startswith("[Page_") else bag[key]).append(line)
    pieces = [bag[key] for key in order]
    if "?" in bag or len(pieces) < 2 or any(len(one) != 1 for one in pieces):
        return flat                              # 칸 순서대로 — 지금과 같다
    line = " | ".join(one[0] for one in pieces)
    return marks + ([line] if line.strip() else [])


def _group(group: tree.Group, pen: _Pen, depth: int = 0) -> List[str]:
    """묶음 하나. **자식의 렌더링 결과를 조합한다.**"""
    out: List[str] = []
    if group.kind == "row":
        owner = pen.node.get(group.head.rsplit(".r", 1)[0])
        if owner is not None and _attr(owner, "row_pipe"):
            # 퇴화 표 (U-2 규칙 ② · D-73). `key_value` 는 아래로 간다
            return _row_pipe(group, pen, depth)
        # **한 행을 한 줄** (D-18). 자식의 렌더링 결과를 한 칸 공백으로 이어
        # 붙이기만 한다 — 셀의 **내용을 읽지 않는다.** 구분자 셀만 공백을
        # 달리 붙이는 규칙은 넣지 않는다 (폴드 원칙 D-05). 그래서 우리는
        # `문서번호 : 값` 이고 정답지는 `문서번호: 값` 이다 (의도적 차이)
        pieces: List[str] = []
        for item in group.members:
            got = (_group(item, pen, depth) if isinstance(item, tree.Group)
                   else _paragraph(item, pen, lead=not pieces,
                                  mark=False))
            pieces.extend(piece for piece in got if piece.strip())
        return [" ".join(pieces)] if pieces else []
    if group.kind == "table":
        head = next((m for m in group.members
                     if isinstance(m, refined.Node) and m.path == group.head),
                    None)
        # 표 노드는 `_paragraph` 를 거치지 않으므로 여기서 낸다
        out.extend(_page_mark(pen.node.get(group.head)))
        detail = head.detail if head is not None else group.detail
        # **데이터 표만 캡션을 앞뒤로 가른다.** 표가 한 블록이라 그 바깥에
        # 둘 자리가 앞 또는 뒤뿐이기 때문이다. 격자와 퇴화 표는 풀어서 블록이
        # 여럿이 되므로 **배치된 순서 그대로** 내야 한다 — 가르면 격자의
        # `그림3 · 캡션3 · 그림4 · 캡션4` 가 `그림3 · 그림4 · 캡션3 · 캡션4`
        # 로 뭉친다 (실측 `L1_naive body[44]`)
        captions = ([m for m in group.members
                     if isinstance(m, refined.Node) and m.tag == "caption"]
                    if detail == "data" else [])
        # **배치된 순서**로 가른다. 경로 번호로 보면 Materialize 의 M2′ 가
        # 옮긴 것을 무시한다 — 실측으로 `표 2` 캡션이 표 뒤로 밀렸다
        order = [m.path for m in group.members
                 if isinstance(m, refined.Node)]
        head_at = order.index(group.head) if group.head in order else 0
        before = [m for m in captions if order.index(m.path) < head_at]
        after = [m for m in captions if m not in before]
        for item in before:
            out.extend(_paragraph(item, pen))
        # **표로 낼지 풀지는 `unwrap` 이 정한다** (D-91).
        #
        #     data                       늘 표다
        #     grid · key_value           늘 푼다 (정책 범위 밖)
        #     degenerate_* · unwrap 1    푼다 — (가) 1×1 또는 (나) 정렬용
        #     degenerate_* · unwrap 0    **표로 낸다** — 선·음영·머리가 있다
        #
        # 라벨 어휘를 여기서 다시 읽지 않는다 (D-05) — `unwrap` 이 없는
        # 퇴화 표면 표로 내고, `grid`·`key_value` 는 그 판정 대상이 아니다
        degen = detail in ("degenerate_row", "degenerate_col")
        as_table = detail == "data" or (degen
                                        and not _attr(head, "unwrap"))
        if as_table:
            label = _nested_label(head) if head is not None else ""
            if label:
                out.append(label)
            out.extend(_data_table(group, pen))
        else:
            # **퇴화 표와 격자는 푼다** (M1·M5). 셀을 블록으로 낸다
            for item in group.members:
                if isinstance(item, tree.Group):
                    out.extend(_group(item, pen, depth))
                elif item.path != group.head and item not in captions:
                    out.extend(_paragraph(item, pen))
        for item in after:
            out.extend(_paragraph(item, pen))
        return out

    if group.kind == "list":
        # 목록 **앞**에서 낸다. 항목 안에서 내면 표식이 항목의 글자 자리를
        # 차지한다 (`_paragraph` 의 `mark` 참조)
        return _page_mark(pen.node.get(group.head)) + _list(group, pen, depth)

    for item in group.members:
        if isinstance(item, tree.Group):
            out.extend(_group(item, pen, depth))
        else:
            out.extend(_paragraph(item, pen))
    if group.kind == "section":
        # **각주 정의는 그 각주를 쓴 절의 끝에 둔다.** 근거:
        # `L2_complex:23` 의 참조와 `:27` 의 정의 사이에 25 줄이 있고 둘이
        # 같은 절이다. 문서 끝에 모으면 참조와 멀어져 청킹에서 끊긴다
        for ident in pen.pending():
            show, body = pen.footnotes.get(ident, ("", ""))
            if body:
                out.append("[^%s]: %s" % (show, body))
    return out


def _order(path: str) -> Tuple[int, ...]:
    return tuple(int(x) for x in re.findall(r"\d+", path))


def _nested_label(head: refined.Node) -> str:
    """중첩 표의 라벨 (`emitter.md` §2-17)."""
    seq = _attr(head, "origin_seq")
    if not seq:
        return ""
    number = _attr(head, "origin_number")
    bits = [_attr(head, "origin_row"), _attr(head, "origin_col")]
    tail = " · ".join([x for x in ["표 %s" % number if number else ""]
                       + bits if x])
    label = "**중첩 표 %s**" % ("%s-%s" % (number, seq) if number else seq)
    return "%s (%s)" % (label, tail) if tail else label


def _list(group: tree.Group, pen: _Pen, depth: int,
           pad: str = "") -> List[str]:
    """목록. `detail` 이 갈래, 들여쓰기는 **부모 표지 너비**다.

    근거: 정답지가 불릿 아래는 2칸(`L1_spec02:143`), 번호 아래는 3칸
    (`L2_complex:150`)으로 들여쓴다. `- ` 는 두 글자, `1. ` 은 세 글자다 —
    자식이 부모 표지 **뒤**에서 시작하는 것이 CommonMark 의 모양이다.
    """
    out: List[str] = []
    count = 0
    mark = "-"
    for item in group.members:
        if isinstance(item, tree.Group):
            inner = pad + " " * len(mark + " ")
            out.extend(_list(item, pen, depth + 1, inner)
                       if item.kind == "list" else
                       _group(item, pen, depth + 1))
            continue
        body = _paragraph(item, pen, mark=False)
        if not body:
            continue
        count += 1
        # **계산한 번호 글자를 그대로 쓴다** (S-2). Markdown 이 다시
        # 번호를 매기는 `1.` 표지를 쓰지 않는다 — `3)` 은 CommonMark 에서
        # 시작 번호가 3 인 목록이라 값이 보존된다.
        #
        # 글머리표는 지금처럼 `-` 다. 번호가 없으면(라벨이 없거나 보이지
        # 않는 번호) 세던 값으로 돌아간다
        got = pen.numbers.get(item.path)
        if item.detail != "ordered":
            mark = "-"
        elif got is not None and got.text:
            mark = got.text
        else:
            mark = "%d." % count
        out.append("%s%s %s" % (pad, mark, body[0]))
        for extra in body[1:]:
            out.append("%s%s%s" % (pad, " " * len(mark + " "), extra))
    if depth:
        return out
    # **한 블록이다.** 항목 사이에 빈 줄이 들어가면 느슨한 목록이 된다
    return ["\n".join(out)] if out else []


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


# 블록 노드를 찍는 규칙 — **종류마다 하나**다. 규칙이 없는 종류는 `KeyError`
# 로 멈춘다. 조용히 빠뜨리면 그 블록이 출력에서 사라진다
_BLOCK = {
    ir2.Unlowered: lambda node: node.text,
    ir2.FootnoteDef: lambda node: "[^%s]: %s" % (node.label, node.text),
}


def render(doc: ir0.Document, labels, result,
           prefix: str = "media") -> Output:
    """IR₁ 트리를 Markdown 으로 — **ℓ 로 IR₂ 를 만들고 E 로 찍는다** (D-122).

    `prefix` 는 이미지 링크의 접두사다 (D-38). 기본값이 `media` 이므로
    `render(doc, labels, result)` 를 그대로 부르는 쪽은 전과 같다.
    """
    # **함수 안에서 가져온다.** `lower` 가 이 모듈의 블록 함수를 빌려 쓰므로
    # 모듈 수준에서 가져오면 순환이다. 빌림은 Q-90c 가 끝나면 없어진다
    from . import lower
    _INDEX.clear()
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
