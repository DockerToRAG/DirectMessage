# -*- coding: utf-8 -*-
"""ℓ — IR₁ 트리를 IR₂ 로 내린다 (D-122 · 회의록 §7-4·§7-5).

**GFM 이 무엇을 담을 수 있는가에 관한 결정은 여기서** 한다. E
(`emit._write`)는 판단 없이 찍기만 한다.

## 지금 걸음 (Q-90b) — 표 밖의 블록과 목록

여기서 직접 내리는 것

```text
머리글        Front
각주 정의      FootnoteDef — 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝
절            펼친다 — IR₂ 에는 절 노드가 없다
쪽 표식        PageMark — 블록 앞. 목록은 묶음 앞
제목          Heading — 수준 1~6 접기 · 접힘 기록 · 번호 앞붙임
문단 · 캡션    Paragraph — 캡션은 Strong(표) · Emph(그 밖)
그림          Paragraph 안의 Image — 글자와 한 줄, 또는 블록 둘
수식 블록      MathBlock — 수식 하나와 식 번호뿐인 문단
인용          BlockQuote
목록          List · ListItem — 표지 고르기
```

인라인 글자는 아직 `UnloweredInline` 이다 — `emit` 의 인라인 함수(`_inline`
· `_squeeze` · `_unmark` · `_lead_escape`)를 빌려 만든 글자다 (Q-90d).

**표 · 그림 묶음 · 차트**는 `emit` 의 블록 함수(`_group`·`_chart_table`)를
빌려 그 문자열을 `ir2.Unlowered` 로 감싼다 (Q-90c). 빌린 함수 **안**에서
그리는 절(표 안의 절)은 그 함수가 각주 정의까지 문자열로 낸다.

## 표 안 경로도 여기를 지난다

표 안 문단 · 목록 · 꺼낸 전폭 행의 제목은 아직 `emit` 이 문자열로 그린다
(Q-90c). 그 자리(`emit._paragraph`·`_list`·`_heading_line`·`_page_mark`)는
**여기 함수를 부르고 E 로 찍는 어댑터**다. 판단을 두 벌로 두지 않는다 —
두 곳이 따로 세면 한쪽만 고쳐진다 (F-30 이 그 꼴이었다).

그래서 `emit._paragraph` 를 바꿔 끼우는 측정 도구는 **표 밖 문단을 못
본다.** 그런 도구는 머리에서 멈춘다 (Q-90b).

## 순서가 출력의 일부다

`_Pen.image` 는 그림 이름(`img001…`)을 **부른 순서로** 매기고, 각주의 보이는
번호와 정의의 자리는 `_inline` 과 `_Pen.pending` 을 **부른 순서와 자리**에서
나온다. 그래서 `render` 가 걷던 순서를 그대로 걷는다 — 루트의 member 를
차례로, 절 안에서는 member 를 차례로 걸은 뒤 그 절의 각주를 낸다. 문단
하나 안에서는 글자(`_inline`)를 먼저 만들고 그림 이름을 그 뒤에 매긴다.
순서를 바꾸면 이름과 번호가 바뀐다.

## 빌린 함수는 모듈 속성으로 부른다

`emit._group(…)` 꼴로 부르고 이름을 따로 가져오지 않는다. 측정 도구가
`emit._group` 을 바꿔 끼워 표의 출력을 엿본다 (`05_external/tools/f21_dup.py`
등). 이름을 가져오면 여기서 부른 몫이 그 도구를 비켜 간다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional

from . import emit, ir0, ir2, omml
from .ir1 import tree


def lower(doc: ir0.Document, result, pen: emit._Pen) -> ir2.Document:
    """IR₁ 트리(`result.tree`)를 IR₂ 문서로. **`render` 가 걷던 순서 그대로.**

    `pen` 은 세는 상태(그림 이름 · 쓰인 각주 · 접힌 제목)다. 부르는 쪽이
    만들어 넘기고, 걷고 난 뒤 그 상태를 읽는다.
    """
    notes = _note_sources(doc, pen)
    blocks: List[ir2.Block] = []
    for member in result.tree.members:
        if isinstance(member, tree.Group) and member.kind == "part":
            continue               # 머리말·꼬리말·각주는 내보내지 않는다
        blocks.extend(_member(member, pen, notes))
    # 절에 담기지 못한 각주(절 밖에서 쓰인 것)는 문서 끝에 둔다
    blocks.extend(_notes(pen, notes))
    return ir2.Document(front=_front(doc, result.nodes),
                        blocks=tuple(blocks))


def _member(item, pen: emit._Pen,
            notes: Dict[str, str]) -> List[ir2.Block]:
    """member 하나. 절은 펼치고, 목록과 잎은 내리고, 나머지는 빌린다."""
    if isinstance(item, tree.Group) and item.kind == "section":
        out: List[ir2.Block] = []
        for one in item.members:
            out.extend(_member(one, pen, notes))
        # **각주 정의는 그 각주를 쓴 절의 끝에 둔다.** 문서 끝에 모으면
        # 참조와 멀어져 청킹에서 끊긴다 (`emit._group` 의 같은 규칙)
        return out + _notes(pen, notes)
    if isinstance(item, tree.Group) and item.kind == "list":
        # 쪽 표식은 목록 **앞**에서 낸다. 항목 안에서 내면 표식이 항목의
        # 글자 자리를 차지한다 (`emit._paragraph` 의 `mark` 참조)
        made = list_node(item, pen)
        return (_marked(pen.node.get(item.head))
                + ([made] if made.items else []))
    if isinstance(item, tree.Group):
        return [ir2.Unlowered(text=text, src=item.head)
                for text in emit._group(item, pen)]
    return _marked(item) + paragraph(item, pen)


def _marked(node) -> List[ir2.Block]:
    mark = page_mark(node)
    return [mark] if mark is not None else []


def page_mark(node) -> Optional[ir2.PageMark]:
    """쪽 표식. 걸친 블록은 범위다. **자신의 속성만 본다.**

    `page` 속성은 Materialize 가 **쪽을 여는 블록에만** 실었다 (D-35).
    그래서 "속성이 있으면 낸다" 로 끝나고 이웃 노드를 견주지 않는다 —
    D-05 의 폴드 원칙이다.

    **두 쪽 이상에 걸친 블록은 범위로 낸다** (D-35 보강 · 사용자 결정
    2026-12-09). 그 범위가 `page_span`(`시작-끝`)이다. 범위를 내면 블록
    **안에서만** 지나간 쪽이 출력에 남는다 — 전에는 번호가 건너뛴 자리로만
    보였다.

    `page` 가 없으면 **내지 않는다.** `page_span` 만 있는 블록은 쪽이 오르지
    않은 블록이고, 그 쪽의 표식은 그 쪽을 연 앞 블록이 이미 냈다 — 여기서
    내면 같은 쪽이 두 번 나간다.

    셀 안 문단에는 이 속성이 붙지 않으므로(경로가 `body[N]` 뿐이다) 표
    안에서는 나오지 않는다.
    """
    page = emit._attr(node, "page") if node is not None else ""
    if not page:
        return None
    first, _, last = (emit._attr(node, "page_span") or page).partition("-")
    return ir2.PageMark(first=int(first), last=int(last or first),
                        src=node.path)


def heading(node, body: str, number: str = "",
            pen: Optional[emit._Pen] = None) -> ir2.Heading:
    """제목. **수준을 정하는 자리는 여기 하나다.**

    표 밖 제목(`paragraph`)과 꺼낸 전폭 행(`emit._data_table` · F-30)이 함께
    쓴다. 두 곳이 따로 세면 한쪽만 고쳐질 수 있다 — F-30 이 바로 그
    꼴이었다.

    수준이 6 을 넘으면 6 으로 접힌다. Markdown 에 `#` 이 여섯까지만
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
    return ir2.Heading(level=level,
                       inlines=(ir2.UnloweredInline(text=body),),
                       src=node.path)


def paragraph(node, pen: emit._Pen, lead: bool = True) -> List[ir2.Block]:
    """문단 하나. 그림과 글자가 함께면 **두 블록**으로 낸다 (§2-16).

    **쪽 표식은 붙이지 않는다** — 부르는 쪽(`_member` · `emit._paragraph`)이
    앞에 붙인다. 여기에 `return` 이 여럿이라 각각에 붙이면 하나를 빠뜨린다
    (실측으로 겪었다). 목록 항목은 붙이지 않는다 — 표식이 항목의 글자
    자리를 차지한다.

    `lead=False` 는 **이 블록이 줄 머리에 놓이지 않는다**는 뜻이다. 줄 머리
    escape 를 건너뛴다 — 행 묶음(D-18)이 뒷칸을 이어 붙일 때 `2026. 01` 이
    `\\2026. 01` 로 나오는 것을 막는다. 부르는 쪽이 자리를 알고, 문단은 자기
    글자만 본다.
    """
    para = pen.source.get(node.path)
    if para is None:
        return []
    body = emit._squeeze(emit._inline(para.inlines, pen, False))
    shots = emit._pictures(para)
    alt = emit._attr(node, "alt")
    pointer = emit._attr(node, "ref_label")
    if pointer:
        body = ("%s (중첩 표 %s 참조)" % (body, pointer)).strip()

    if node.tag == "caption":
        if not body:
            return []
        # **겹치지 않는다.** 캡션 문단은 Word 에서 이미 굵은 경우가 많고
        # 그대로 감싸면 `****…****` 가 된다. 정답지는 표 캡션을 굵게 한
        # 번, 그림 캡션을 기울임 한 번만 쓴다 (`L1_naive:32 · 57`)
        wrap = ir2.Strong if node.detail == "table" else ir2.Emph
        text = ir2.UnloweredInline(text=emit._unmark(body))
        return [ir2.Paragraph(inlines=(wrap(inlines=(text,)),),
                              src=node.path)]

    if node.tag == "heading":
        # **구조적 굵게를 벗긴다.** `#` 가 이미 제목을 말한다. 정답지도
        # `#### 4.2.1 시험 장비` 로 적는다 (`L1_spec02:123`, 원문은 굵다)
        return ([heading(node, emit._unmark(body),
                         pen.number_of(node.path), pen)]
                if body else [])

    # **떠 있지 않은 그림은 글자와 한 줄에 둔다.** 정답지가
    # `![](media/img005.png) 공기 누설 시험기 …` 로 적는다
    # (`L1_spec02:125`). 인라인 그림은 글 흐름 **안**에 있다는 선언이므로
    # 블록으로 떼면 그 선언을 버리는 것이다
    if (body and shots and not emit._attr(node, "anchor")
            and all(isinstance(x, ir0.Drawing) and not x.anchored
                    for x in shots)):
        # **줄 머리 escape 를 걸지 않는다.** 글자가 그림 뒤에 오므로 줄
        # 머리가 아니다 — 목록 표지로 읽힐 자리가 아닌데 피하면 `\1. ` 이
        # 출력에 남는다 (D-05 의 위치 문맥)
        inlines: List[ir2.Inline] = []
        for shot in shots:
            inlines.append(ir2.Image(url=pen.image(shot.target), alt=alt))
            inlines.append(ir2.UnloweredInline(text=" "))
        inlines.append(ir2.UnloweredInline(text=body))
        return [ir2.Paragraph(inlines=tuple(inlines), src=node.path)]

    math = _math_block(para, node.path)
    if math is not None:
        return [math]

    # **인용은 서식이다.** 구조를 바꾸지 않는다 — 줄 머리에 `> ` 를 붙일
    # 뿐이고 블록의 자리는 그대로다. 근거: `L1_spec02:29 · 121` ·
    # `L1_naive:151`. 라벨은 DQ 가 붙였다.
    # **줄 전체를 감싼 강조를 벗긴다.** `> ` 가 이미 인용을 말한다.
    # 정답지도 `> "모듈은…"` 으로 적는다 (`L1_naive:151`, 원문은 기울임).
    # 제목과 머리행에서 쓴 것과 같은 규칙이다. 그림 블록은 `![` 로
    # 시작하고 `)` 로 끝나므로 벗길 것이 없다
    quote = node.tag == "quote"

    def own(text: str) -> str:
        return emit._unmark(text) if quote else text

    pieces: List[ir2.Block] = []
    for shot in shots:
        if isinstance(shot, ir0.Chart):
            pieces.append(ir2.Unlowered(
                text=own("\n".join(emit._chart_table(shot))), src=node.path))
        else:
            pieces.append(ir2.Paragraph(
                inlines=(ir2.Image(url=pen.image(shot.target), alt=alt),),
                src=node.path))
    blocks = pieces
    if body:
        line = ir2.Paragraph(inlines=(ir2.UnloweredInline(
            text=own(emit._lead_escape(body) if lead else body)),),
            src=node.path)
        # `anchor = after_text` 면 글자가 먼저다. 그 밖은 IR₀ 순서를 따른다
        blocks = ([line] + pieces
                  if emit._attr(node, "anchor") == "after_text"
                  else pieces + [line])
    if quote:
        return [ir2.BlockQuote(blocks=(one,), src=node.path)
                for one in blocks]
    return blocks


_TAG = re.compile(r"^\((\d+)\)$")


def _math_block(para: ir0.Paragraph, src: str) -> Optional[ir2.MathBlock]:
    """수식 **하나와 식 번호**뿐인 문단 → `MathBlock`.

    근거: 정답지가 `$$\\sigma = \\frac{F}{A} \\tag{1}$$` 로 적는다
    (`L2_math:132`). 원문은 인라인 수식 + 탭 + `(1)` 이고, 번호를 버리면
    식을 참조할 수 없다.

    **글자 모양으로 판정하지 않는다** — 문단의 **구성**을 본다. 수식 하나,
    괄호 안 숫자 하나, 그 밖에는 빈 런과 탭뿐이어야 한다.
    """
    maths = [x for x in para.inlines if isinstance(x, ir0.Math)]
    if len(maths) != 1:
        return None
    rest = []
    for item in para.inlines:
        if isinstance(item, (ir0.Math, ir0.Tab)):
            continue
        if isinstance(item, ir0.Run):
            if item.text.strip():
                rest.append(item.text.strip())
            continue
        return None                    # 그림·링크 등이 섞였다
    if len(rest) != 1:
        return None
    found = _TAG.match(rest[0])
    if not found:
        return None
    tex = omml.to_latex(maths[0].xml)
    return (ir2.MathBlock(tex=tex, tag=found.group(1), src=src)
            if tex else None)


def list_node(group: tree.Group, pen: emit._Pen,
              depth: int = 0) -> ir2.List:
    """목록 묶음 → `List`. **표지를 고르는 자리는 여기다** — 들여쓰기는 E 다.

    하위 목록은 **앞서 낸 항목**의 블록이 된다 — E 가 그 항목의 표지 폭만큼
    들여 찍는다. 낸 항목이 없는데 나온 하위 목록은 붙을 항목이 없으므로
    `ir2.UnloweredNest` 로 둔다. 폭은 마지막에 낸 표지(없으면 `-`)의
    폭이다 — 지금 출력의 꼴이다.

    IR₁ 은 하위 목록을 늘 항목 뒤에 둔다 (D-142). 그래도 여기에 온다 —
    앞 항목이 모두 **낸 블록이 없는**(글자도 그림도 없는) 번호 문단이면
    `paragraph` 가 그 항목을 내지 않는다. 그 하위 목록의 자리는 아직
    정하지 않았다.
    코퍼스에 나오면 그때 정한다 — 후보는 D-142 원칙대로 부모 수준으로 올리기.

    `depth` 는 목록 안의 목록 아닌 묶음을 빌려 그릴 때 넘긴다
    (`emit._group`).
    """
    items: List[object] = []
    count = 0
    mark = "-"
    for member in group.members:
        if isinstance(member, tree.Group):
            if member.kind != "list":
                # **목록 안의 목록 아닌 묶음** — 들여쓰기 없이 목록 블록에
                # 붙는다. GFM 목록 노드에 못 담는 꼴이고, 꼴을 바꾸는 것은
                # 판단 변경이다 (Q-90b) — 임시 노드로 둔다
                items.extend(ir2.Unlowered(text=text, src=member.head)
                             for text in emit._group(member, pen, depth + 1))
                continue
            inner = list_node(member, pen, depth + 1)
            if items and isinstance(items[-1], ir2.ListItem):
                items[-1] = dataclasses.replace(
                    items[-1], blocks=items[-1].blocks + (inner,))
            else:
                items.append(ir2.UnloweredNest(width=len(mark + " "),
                                               inner=inner,
                                               src=member.head))
            continue
        blocks = paragraph(member, pen)
        if not blocks:
            continue
        count += 1
        # **계산한 번호 글자를 그대로 쓴다** (S-2). Markdown 이 다시
        # 번호를 매기는 `1.` 표지를 쓰지 않는다 — `3)` 은 CommonMark 에서
        # 시작 번호가 3 인 목록이라 값이 보존된다.
        #
        # 글머리표는 지금처럼 `-` 다. 번호가 없으면(라벨이 없거나 보이지
        # 않는 번호) 세던 값으로 돌아간다
        got = pen.numbers.get(member.path)
        if member.detail != "ordered":
            mark = "-"
        elif got is not None and got.text:
            mark = got.text
        else:
            mark = "%d." % count
        items.append(ir2.ListItem(marker=mark, blocks=tuple(blocks),
                                  src=member.path))
    return ir2.List(items=tuple(items), src=group.head)


def _notes(pen: emit._Pen,
           notes: Dict[str, str]) -> List[ir2.FootnoteDef]:
    """아직 정의를 내지 않은 각주를 **쓰인 순서로**. 부른 자리가 그 자리다."""
    out: List[ir2.FootnoteDef] = []
    for ident in pen.pending():
        show, body = pen.footnotes.get(ident, ("", ""))
        if body:
            out.append(ir2.FootnoteDef(label=show, text=body,
                                       src=notes.get(ident, "")))
    return out


def _note_sources(doc: ir0.Document, pen: emit._Pen) -> Dict[str, str]:
    """각주 `w:id` → 그 각주에서 **글자가 있는 첫 문단**의 IR₁ 경로.

    `FootnoteDef.src` 다 (감독 결정 · Q-90a 질문). 정의의 글자를 만드는
    `render` 의 각주 표와 같은 각주를 고른다 — 글자가 없는 각주는 건너뛰고,
    같은 `w:id` 가 둘이면 뒤의 것이다. 그 경로의 IR₁ 노드가 없으면 빈 값이다.
    """
    out: Dict[str, str] = {}
    for part in doc.parts:
        if part.kind != "footnotes":
            continue
        # 각주의 블록은 파트의 평평한 블록 열에 **같은 객체로** 들어 있다
        # (`parse._part_blocks`). 경로의 색인은 그 열의 자리다
        place = {id(block): index for index, block in enumerate(part.blocks)}
        for note in part.notes:
            first = next((block for block in note.blocks
                          if isinstance(block, ir0.Paragraph)
                          and block.text.strip()), None)
            if first is None:
                continue
            index = place.get(id(first))
            path = "%s[%d]" % (part.name, index) if index is not None else ""
            out[note.ident] = path if path in pen.node else ""
    return out


def _front(doc: ir0.Document, nodes) -> ir2.Front:
    """머리글 — 원본 파일 이름과 문서 제목.

    제목은 문서 속성(`core/title`)이 먼저고, 없으면 글자가 있는 첫 제목이다.
    """
    title = ""
    prop = doc.props.get("core/title")
    if prop is not None:
        title = prop.get("value", "").strip()
    if not title:
        title = next((n.text.strip() for n in nodes
                      if n.tag == "heading" and n.text.strip()), "")
    return ir2.Front(source_file=doc.source, doc_title=title)
