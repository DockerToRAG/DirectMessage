# -*- coding: utf-8 -*-
"""ℓ — IR₁ 트리를 IR₂ 로 내린다 (D-122 · 회의록 §7-4·§7-5).

**GFM 이 무엇을 담을 수 있는가에 관한 결정은 여기서** 한다. E
(`emit._write`)는 판단 없이 찍기만 한다.

## 블록은 전부 여기서 내린다 (Q-90b · Q-90c)

```text
머리글        Front
각주 정의      FootnoteDef — 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝
절            펼친다 — IR₂ 에는 절 노드가 없다. 표 · 행 안의 절도 같다
쪽 표식        PageMark — 블록 앞. 목록은 묶음 앞 · 표는 캡션 앞
제목          Heading — 수준 1~6 접기 · 접힘 기록 · 번호 앞붙임
문단 · 캡션    Paragraph — 캡션은 Strong(표) · Emph(그 밖)
그림          Paragraph 안의 Image — 글자와 한 줄, 또는 블록 둘
수식 블록      MathBlock — 수식 하나와 식 번호뿐인 문단
인용          BlockQuote
목록          List · ListItem — 표지 고르기
표            Table(align, head, rows) — 낼지 풀지 · 조각 · 머리 · 전폭 행 · 칸
행 묶음        Paragraph — 한 행을 한 줄 (D-18 · D-73)
차트          Paragraph(제목 줄) + Table
그림 묶음      담은 블록을 차례로
```

인라인 글자는 아직 `UnloweredInline` 이다 — `emit` 의 인라인 함수(`_inline`
· `_squeeze` · `_unmark` · `_lead_escape` · `_escape`)를 빌려 만든 글자다
(Q-90d). 표 칸의 글자도 그렇다.

## 행 한 줄은 찍은 글자 위에서 정한다

행 묶음(`_row` · `_row_pipe`)은 칸의 블록을 **E 로 찍은 글자**를 잇는다. 그
규칙 — 빈 글자를 빼고, `[Page_` 로 시작하는 줄을 표식으로 앞에 두고, 칸마다
한 줄일 때만 `' | '` 로 잇는다 — 이 찍은 글자 위에서 정의돼 있기 때문이다.
구조로 다시 적으면 판단이 바뀐다. 그래서 **ℓ 이 E 를 부르는 자리가 여기
하나다**(`_printed`). 이은 글자는 임시 인라인이다.

## 순서가 출력의 일부다

`_Pen.image` 는 그림 이름(`img001…`)을 **부른 순서로** 매기고, 각주의 보이는
번호와 정의의 자리는 `_inline` 과 `_Pen.pending` 을 **부른 순서와 자리**에서
나온다. 그래서 `render` 가 걷던 순서를 그대로 걷는다 — 루트의 member 를
차례로, 절 안에서는 member 를 차례로 걸은 뒤 그 절의 각주를 낸다. 문단
하나 안에서는 글자(`_inline`)를 먼저 만들고 그림 이름을 그 뒤에 매긴다.
표 안에서는 행을 차례로, 행 안에서는 열을 차례로 칸 글자를 만든다 — 칸 안
그림 이름도 그 순서다. 순서를 바꾸면 이름과 번호가 바뀐다.

## 빌린 함수는 모듈 속성으로 부른다

`emit._inline(…)` 꼴로 부르고 이름을 따로 가져오지 않는다. 측정 도구가
`emit` 의 함수를 바꿔 끼워 출력을 엿본다. 이름을 가져오면 여기서 부른 몫이
그 도구를 비켜 간다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional

from . import emit, grid, ir0, ir2, omml
from .ir1 import tree


def lower(doc: ir0.Document, result, pen: emit._Pen) -> ir2.Document:
    """IR₁ 트리(`result.tree`)를 IR₂ 문서로. **`render` 가 걷던 순서 그대로.**

    `pen` 은 세는 상태(그림 이름 · 쓰인 각주 · 접힌 제목)다. 부르는 쪽이
    만들어 넘기고, 걷고 난 뒤 그 상태를 읽는다.
    """
    _INDEX.clear()             # 칸 경로 캐시는 문서 하나 동안만 산다
    notes = _note_sources(doc, pen)
    blocks: List[ir2.Block] = []
    for member in result.tree.members:
        if isinstance(member, tree.Group) and member.kind == "part":
            continue               # 머리말·꼬리말·각주는 내보내지 않는다
        blocks.extend(_member(member, pen, notes))
    # 절에 담기지 못한 각주(절 밖에서 쓰인 것)는 문서 끝에 둔다
    blocks.extend(_notes(pen, notes))
    return ir2.Document(front=_front(doc, result.nodes),
                        blocks=tuple(_flat(blocks)))


def _member(item, pen: emit._Pen,
            notes: Dict[str, str]) -> List[ir2.Block]:
    """member 하나. 절은 펼치고, 묶음은 종류대로 내리고, 잎은 문단이다.

    표 · 행 · 그림 묶음 **안**에서도 이 함수를 지난다 — 표 칸의 절 · 목록 ·
    중첩 표가 표 밖과 같은 규칙으로 내려간다.
    """
    if isinstance(item, tree.Group) and item.kind == "section":
        out: List[ir2.Block] = []
        for one in item.members:
            out.extend(_member(one, pen, notes))
        # **각주 정의는 그 각주를 쓴 절의 끝에 둔다.** 근거:
        # `L2_complex:23` 의 참조와 `:27` 의 정의 사이에 25 줄이 있고 둘이
        # 같은 절이다. 문서 끝에 모으면 참조와 멀어져 청킹에서 끊긴다
        return out + _notes(pen, notes)
    if isinstance(item, tree.Group) and item.kind == "list":
        # 쪽 표식은 목록 **앞**에서 낸다. 항목 안에서 내면 표식이 항목의
        # 글자 자리를 차지한다 — 실측으로 `- [Page_1]\nUnchecked` 가 나왔다
        made = list_node(item, pen, notes)
        return (_marked(pen.node.get(item.head))
                + ([made] if made.items else []))
    if isinstance(item, tree.Group) and item.kind == "table":
        return _table(item, pen, notes)
    if isinstance(item, tree.Group) and item.kind == "row":
        return _row(item, pen, notes)
    if isinstance(item, tree.Group):
        # 그림 묶음 — 담은 것을 **배치된 순서 그대로** 낸다
        out = []
        for one in item.members:
            out.extend(_member(one, pen, notes))
        return out
    return _marked(item) + paragraph(item, pen)


def _flat(blocks) -> List[ir2.Block]:
    """**블록 자리에서는** `UnloweredGlue` 를 풀어 그 블록들로 둔다.

    빈 줄로 이은 한 블록과 같은 블록 여럿은 블록 자리(문서 · 인용)에서
    찍은 바이트가 같다. 바이트가 갈리는 자리(목록 항목 · 행 한 줄)에서는
    풀지 않는다.
    """
    out: List[ir2.Block] = []
    for block in blocks:
        if isinstance(block, ir2.UnloweredGlue):
            out.extend(block.blocks)
        else:
            out.append(block)
    return out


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

    문단 제목(`paragraph`)과 꺼낸 전폭 행(`_data_table` · F-30)이 함께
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

    **쪽 표식은 붙이지 않는다** — 부르는 쪽(`_member`)이 앞에 붙인다.
    여기에 `return` 이 여럿이라 각각에 붙이면 하나를 빠뜨린다 (실측으로
    겪었다). 목록 항목과 이어 붙이는 행(`_row`)은 붙이지 않는다 — 표식이
    항목의 글자 자리를 차지한다.

    차트는 `_chart` 가 내린 블록 하나다 — 표가 있으면 `UnloweredGlue` 이고
    블록 자리에서 풀린다 (`_flat`).

    `lead=False` 는 **이 블록이 줄 머리에 놓이지 않는다**는 뜻이다. 줄 머리
    escape 를 건너뛴다 — 행 묶음(D-18)이 뒷칸을 이어 붙일 때 `2026. 01` 이
    `2026\\. 01` 로 나오는 것을 막는다. 부르는 쪽이 자리를 알고, 문단은 자기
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
        # 머리가 아니다 — 목록 표지로 읽힐 자리가 아닌데 피하면 `1\. ` 이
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
        if not quote:
            return text
        # **벗긴 뒤 한 번 더 피한다** (F-79). 벗기면 줄 머리가 새로 드러난다
        # — `**- 항목**` 이 `- 항목` 이 되어 인용 안의 목록으로 읽힌다.
        # 순서만 뒤집으면(벗기기 → 피하기) `* * * *` 가 강조로 읽혀 벗겨지고
        # 글자 둘이 사라진다. 먼저 피한 줄은 표지에 `\` 가 들어가 다시 걸리지 않는다
        bare = emit._unmark(text)
        return emit._lead_escape(bare) if lead else bare

    pieces: List[ir2.Block] = []
    for shot in shots:
        if isinstance(shot, ir0.Chart):
            pieces.append(_chart(shot, quote, node.path))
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
        return [ir2.BlockQuote(blocks=tuple(_flat([one])), src=node.path)
                for one in blocks]
    return blocks


def _chart(chart: ir0.Chart, quote: bool, src: str) -> ir2.Block:
    """차트 캐시를 제목 줄과 표로. **정답지가 없다** (`emitter.md` §3 Q4).

    표가 있으면 제목 줄과 표를 `UnloweredGlue` 하나로 묶는다 — 지금 출력이
    둘을 **한 블록**으로 낸다 (`ir2.UnloweredGlue` 참조).

    **인용 안에서는 줄 전체를 감싼 강조를 벗긴다** (`paragraph` 의 `own`).
    그 벗기기가 차트 블록 **전체**에 걸리므로 벗겨지는 것은 표가 없을 때
    (블록이 제목 줄뿐일 때)뿐이다 — 표가 있으면 블록이 `|` 로 끝나 벗길
    것이 없다. 그 규칙을 그대로 옮긴다.
    """
    title = (chart.title or "").strip()
    text = ir2.UnloweredInline(text="[차트] %s" % title if title else "[차트]")
    if quote and not chart.series:
        return ir2.Paragraph(inlines=(text,), src=src)
    head = ir2.Paragraph(inlines=(ir2.Strong(inlines=(text,)),), src=src)
    if not chart.series:
        return head
    cats: List[str] = []
    for one in chart.series:
        if one.cat is not None and one.cat.points:
            cats = [str(p.value) for p in one.cat.points]
            break
    names = [(s.name or "계열%d" % (n + 1)) for n, s in
             enumerate(chart.series)]
    depth = max([len(cats)] + [len(s.val.points) if s.val else 0
                               for s in chart.series])
    rows = []
    for index in range(depth):
        row = [cats[index] if index < len(cats) else ""]
        for one in chart.series:
            points = one.val.points if one.val else ()
            row.append(str(points[index].value) if index < len(points) else "")
        rows.append(_text_row(row))
    table = ir2.Table(align=("",) * (len(names) + 1),
                      head=_text_row(["범주"] + names),
                      rows=tuple(rows), src=src)
    return ir2.UnloweredGlue(blocks=(head, table), src=src)


def _text_row(values) -> ir2.Row:
    """글자 열을 표의 행으로. **`|` 만 피한다** — 차트 캐시의 값이다."""
    return ir2.Row(cells=tuple(_cell(emit._escape(value))
                               for value in values))


def _cell(text: str) -> ir2.Cell:
    """판단이 끝난 칸 글자 하나 → `Cell`. 빈 칸은 인라인이 없다."""
    return ir2.Cell(inlines=(ir2.UnloweredInline(text=text),) if text else ())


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
              notes: Dict[str, str]) -> ir2.List:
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

    `notes` 는 목록 안의 목록 아닌 묶음을 내릴 때 넘긴다 (`_member`).
    """
    items: List[object] = []
    count = 0
    mark = "-"
    for member in group.members:
        if isinstance(member, tree.Group):
            if member.kind != "list":
                # **목록 안의 목록 아닌 묶음** — 그 블록을 들여쓰기 없이
                # 목록 블록에 한 줄씩 붙인다. GFM 목록 노드에 못 담는 꼴이고,
                # 꼴을 바꾸는 것은 판단 변경이다 (Q-90b). IR₁ 의 목록 묶음은
                # 항목과 목록만 담으므로(`tree._nest_list`) 지금 트리에서는
                # 오지 않는다
                items.extend(_member(member, pen, notes))
                continue
            inner = list_node(member, pen, notes)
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


# ── 표 ──────────────────────────────────────────────────────────────────


def _table(group: tree.Group, pen: emit._Pen,
           notes: Dict[str, str]) -> List[ir2.Block]:
    """표 묶음 하나 — 표로 내거나, 풀어서 칸을 블록으로 낸다."""
    head = next((m for m in group.members
                 if not isinstance(m, tree.Group) and m.path == group.head),
                None)
    # 표 노드는 `paragraph` 를 거치지 않으므로 여기서 낸다
    out = _marked(pen.node.get(group.head))
    detail = head.detail if head is not None else group.detail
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
                                    and not emit._attr(head, "unwrap"))
    # **표로 나가는 표만 캡션을 앞뒤로 가른다.** 표가 한 블록이라 그
    # 바깥에 둘 자리가 앞 또는 뒤뿐이기 때문이다. 조건이 `data` 가 아니라
    # `as_table` 이다 (F-78 · D-92) — `data` 로 가르면 표로 나가는 퇴화
    # 표의 캡션이 어느 갈래에서도 나가지 않는다. 풀리는 표(격자 · 풀리는
    # 퇴화 표)는 블록이 여럿이 되므로 **배치된 순서 그대로** 내야 한다 —
    # 가르면 격자의 `그림3 · 캡션3 · 그림4 · 캡션4` 가
    # `그림3 · 그림4 · 캡션3 · 캡션4` 로 뭉친다 (실측 `L1_naive body[44]`)
    captions = ([m for m in group.members
                 if not isinstance(m, tree.Group) and m.tag == "caption"]
                if as_table else [])
    # **배치된 순서**로 가른다. 경로 번호로 보면 Materialize 의 M2′ 가
    # 옮긴 것을 무시한다 — 실측으로 `표 2` 캡션이 표 뒤로 밀렸다
    order = [m.path for m in group.members if not isinstance(m, tree.Group)]
    head_at = order.index(group.head) if group.head in order else 0
    before = [m for m in captions if order.index(m.path) < head_at]
    after = [m for m in captions if m not in before]
    for item in before:
        out.extend(_member(item, pen, notes))
    if as_table:
        label = _nested_label(head) if head is not None else None
        if label is not None:
            out.append(label)
        out.extend(_data_table(group, pen))
    else:
        # **퇴화 표와 격자는 푼다** (M1·M5). 셀을 블록으로 낸다
        for item in group.members:
            if isinstance(item, tree.Group) or (
                    item.path != group.head and item not in captions):
                out.extend(_member(item, pen, notes))
    for item in after:
        out.extend(_member(item, pen, notes))
    return out


def _nested_label(head) -> Optional[ir2.Paragraph]:
    """중첩 표의 라벨 (`emitter.md` §2-17). 원점 정보가 없으면 없다."""
    seq = emit._attr(head, "origin_seq")
    if not seq:
        return None
    number = emit._attr(head, "origin_number")
    bits = [emit._attr(head, "origin_row"), emit._attr(head, "origin_col")]
    tail = " · ".join([x for x in ["표 %s" % number if number else ""]
                       + bits if x])
    name = ir2.Strong(inlines=(ir2.UnloweredInline(
        text="중첩 표 %s" % ("%s-%s" % (number, seq) if number else seq)),))
    inlines: List[ir2.Inline] = [name]
    if tail:
        inlines.append(ir2.UnloweredInline(text=" (%s)" % tail))
    return ir2.Paragraph(inlines=tuple(inlines), src=head.path)


def _data_table(group: tree.Group, pen: emit._Pen) -> List[ir2.Block]:
    """데이터 표. **맨 앞·맨 뒤의 전폭 행만 문단으로 꺼낸다** (D-48).

    사이에서는 자르지 않으므로 표가 **하나로** 남는다. 조각 단위 계산도
    사라져 논리 열은 다시 표 단위다 (A-1 · D-39).
    """
    table = pen.tables.get(group.head)
    if table is None:
        return []
    node = pen.node.get(group.head)
    said = emit._attr(node, "head_src")
    plan = _r1(node)
    if not plan:
        return _segment(table, list(range(len(table.rows))), [], set(),
                        pen, group.head, said)

    once = set(_marks(plan, "r1_keep"))
    stop = set(_marks(plan, "r1_cut")) | set(_marks(plan, "r1_drop"))
    drop = set(_marks(plan, "r1_drop"))

    out: List[ir2.Block] = []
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
        # 꺼낸 전폭 행 — **평문으로** 낸다. 셀 글자 렌더링을 그대로 쓰고
        # 자리만 표 밖이다. 표 밖에서는 **줄 머리**가 되므로 줄 머리 escape
        # 를 건다 (F-79) — 안 걸면 `1. …` 이 목록 항목으로 읽힌다.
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
            if first is not None and first.tag == "heading":
                out.append(heading(first, emit._unmark(got.strip()),
                                   pen.number_of(first.path), pen))
            else:
                out.append(ir2.Paragraph(
                    inlines=(ir2.UnloweredInline(
                        text=emit._lead_escape(got.strip())),),
                    src=paths[0]))
    if run:
        out.extend(_segment(table, run, [], once, pen, group.head, said))
    return out


def _segment(table: ir0.Table, rows: List[int], head: List[int],
             once: set, pen: emit._Pen, owner: str,
             head_src: str = "") -> List[ir2.Table]:
    """행 부분집합을 GFM 표 하나로. `head` 는 **앞에 붙일** 행이다.

    논리 열을 **이 조각만으로** 다시 잡는다 (D-42 규칙 5). 붙일 머리 행도
    같이 넘겨 경계가 `𝔅` 에 들어가게 한다 — 안 넘기면 머리 칸이 조각의
    열에 놓이지 않는다.

    병합 칸은 **논리 열 기준으로 값을 반복한다** (D-39) — 폭과 되풀이 횟수를
    `grid.layout` 하나에서 받는다.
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
    align = tuple("center" if _centered(table, c, shape) else ""
                  for c in range(width))
    made = [ir2.Row(cells=tuple(_cell(text) for text in row))
            for row in lines]
    # **한 블록이다.** 줄 사이에 빈 줄이 들어가면 GFM 표가 끊긴다
    return [ir2.Table(align=align, head=made[0], rows=tuple(made[1:]),
                      src=owner)]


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
        return bool(emit._MARKED.match(cell.strip()))

    def filled(cell: str) -> bool:
        return bool(cell.strip())

    # **모든 행**에 적용한다. 머리행이 둘인 표가 있다 — `L2_complex` 의
    # `표 1` 은 `vMerge` 로 0·1 행이 함께 머리글이고 정답지가 둘 다 벗긴다
    # (`:50 · 52`)
    for index, row in enumerate(rows):
        if any(filled(c) for c in row) \
                and all(marked(c) for c in row if filled(c)):
            rows[index] = [emit._unmark(c) if filled(c) else c for c in row]
    for column in range(width):
        here = [row[column] for row in rows if column < len(row)]
        if not any(filled(c) for c in here):
            continue
        if all(marked(c) for c in here if filled(c)):
            for row in rows:
                if column < len(row) and filled(row[column]):
                    row[column] = emit._unmark(row[column])


def _r1(node) -> Dict[str, str]:
    """표 노드가 실은 R1 조각 계획 (D-42). **Materialize 가 만든 맥락이다.**

    ℓ 은 이웃을 보지 않는다 — 자기 노드의 `attrs` 만 읽는다 (D-05).
    """
    if node is None:
        return {}
    return {key: value for key, value in node.attrs
            if key.startswith("r1_")}


def _marks(plan: Dict[str, str], key: str) -> List[int]:
    got = plan.get(key, "")
    return [int(x) for x in got.split(",") if x]


# 칸 → 그 칸이 담은 문단의 경로. `lower` 가 문서마다 비운다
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


def _cell_text(paths, pen: emit._Pen) -> str:
    """셀 하나의 글자. 여러 문단은 `<br>` 로 잇는다 (`emitter.md` §3 Q2)."""
    out = []
    for path in paths:
        para = pen.source.get(path)
        if para is None:
            continue
        body = emit._squeeze(emit._inline(para.inlines, pen, True))
        mark = _cell_mark(path, pen)
        if mark and body:
            body = "%s %s" % (mark, body)
        # **셀 안에서도 참조를 낸다.** 중첩 표를 꺼낸 자리가 바로 셀이다 —
        # 여기서 빼면 `(중첩 표 6-1 참조)` 가 사라진다 (`L2_complex:195`)
        node = pen.node.get(path)
        pointer = emit._attr(node, "ref_label") if node is not None else ""
        if pointer:
            body = ("%s (중첩 표 %s 참조)" % (body, pointer)).strip()
        for shot in emit._pictures(para):
            if isinstance(shot, ir0.Chart):
                body = (body + " **[차트]**").strip()
            else:
                body = (body + " ![](%s)" % pen.image(shot.target)).strip()
        if body:
            out.append(body)
    return "<br>".join(out)


def _cell_mark(path: str, pen: emit._Pen) -> str:
    """칸 안 목록의 표지. **본문 목록(`list_node`)과 같은 규칙이다** (D-77).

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


# ── 행 묶음 ──────────────────────────────────────────────────────────────


def _printed(blocks) -> List[str]:
    """블록마다 E 가 찍는 글자. **행 한 줄만 쓴다** (머리말 참조)."""
    return [emit._BLOCK[type(block)](block) for block in blocks]


def _row(group: tree.Group, pen: emit._Pen,
         notes: Dict[str, str]) -> List[ir2.Block]:
    """행 묶음 하나 — **한 행을 한 줄** (D-18)."""
    owner = pen.node.get(group.head.rsplit(".r", 1)[0])
    if owner is not None and emit._attr(owner, "row_pipe"):
        # 퇴화 표 (U-2 규칙 ② · D-73). `key_value` 는 아래로 간다
        return _row_pipe(group, pen, notes)
    # 자식이 낸 블록의 글자를 한 칸 공백으로 이어 붙이기만 한다 — 셀의
    # **내용을 읽지 않는다.** 구분자 셀만 공백을 달리 붙이는 규칙은 넣지
    # 않는다 (폴드 원칙 D-05). 그래서 우리는 `문서번호 : 값` 이고 정답지는
    # `문서번호: 값` 이다 (의도적 차이).
    #
    # 쪽 표식을 붙이지 않고, **뒷칸은 줄 머리가 아니다**(`lead=False`) —
    # 줄 머리 escape 가 `2026. 01` 을 `2026\. 01` 로 만드는 것을 막는다
    pieces: List[str] = []
    for item in group.members:
        got = (_member(item, pen, notes) if isinstance(item, tree.Group)
               else paragraph(item, pen, lead=not pieces))
        pieces.extend(text for text in _printed(got) if text.strip())
    if not pieces:
        return []
    line = ir2.UnloweredInline(text=" ".join(pieces))
    return [ir2.Paragraph(inlines=(line,), src=group.head)]


_CELL = re.compile(r"^\.r(\d+)c(\d+)")


def _row_pipe(group: tree.Group, pen: emit._Pen,
              notes: Dict[str, str]) -> List[ir2.Block]:
    """퇴화 표의 한 행 — **칸마다 블록이 하나뿐이면** `' | '` 로 잇는다 (D-73).

    ## 칸을 경로로 다시 잡는다

    트리에 "칸" 묶음이 **없다** — `ir1/tree.py` 가 `cells[owner]` 에 셀의
    블록을 평평하게 쌓으므로 한 칸의 문단 둘이 **member 둘**로 보인다.
    그대로 세면 "칸마다 블록 하나" 를 **같은 칸의 문단 둘**로 오인한다
    (실측 `331965935cf7 body[1] r0` — `r0c0` 의 문단 2개를 칸 2개로 셌다).
    그래서 경로의 `cM` 로 칸을 다시 묶는다.

    ## 한 번만 내린다 — 쪽 표식을 붙여서

    `key_value` 처럼 쪽 표식을 끄면 **표식이 사라진다.** 안 이을 때 블록이
    같아야 하므로(퇴화 표의 지금 출력이 칸 순서대로다) 잎을 표 밖과 같이
    (`_member`) 내리고, 쪽 표식은 이은 줄 **앞**에 따로 낸다.
    """
    owner = group.head.rsplit(".r", 1)[0]
    order: List[str] = []
    bag: Dict[str, List[str]] = {}
    flat: List[ir2.Block] = []
    marks: List[ir2.Block] = []
    for item in group.members:
        path = item.head if isinstance(item, tree.Group) else item.path
        found = _CELL.match(path[len(owner):]) if path.startswith(owner) else None
        key = found.group(2) if found else "?"
        got = _member(item, pen, notes)
        flat.extend(got)
        if key not in bag:
            order.append(key)
            bag[key] = []
        for block, text in zip(got, _printed(got)):
            if not text.strip():
                continue
            if text.startswith("[Page_"):
                marks.append(block)
            else:
                bag[key].append(text)
    pieces = [bag[key] for key in order]
    if "?" in bag or len(pieces) < 2 or any(len(one) != 1 for one in pieces):
        return flat                              # 칸 순서대로 — 지금과 같다
    line = " | ".join(one[0] for one in pieces)
    return marks + ([ir2.Paragraph(inlines=(ir2.UnloweredInline(text=line),),
                                   src=group.head)]
                    if line.strip() else [])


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
