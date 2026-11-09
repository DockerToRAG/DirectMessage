"""패스 15 — 셀 안의 표를 바깥으로 꺼낸다 (RQ-NM-16)."""

from __future__ import annotations

import dataclasses
import re
from typing import List, Optional, Tuple

from .. import model
from .captions import CAPTION_TABLE

# 꺼낸 표의 이름과 셀에 남기는 참조. 둘의 번호가 같아야 짝이 맞는다.
IDENTIFIER = "중첩 표 %s"
REFERENCE = " (중첩 표 %s 참조)"
CONTEXT_OPEN = " ("
CONTEXT_CLOSE = ")"
CONTEXT_JOIN = " · "

# 부모 캡션에서 번호만 뽑는다. **검출**은 패스 4 가 이미 했다 — 여기서는 표시된
# 캡션의 텍스트에서 숫자를 읽을 뿐이다.
_PARENT_NUMBER = re.compile(r"^표\s*(\d+)")


def _parent_number(block: Optional[model.Block]) -> str:
    """부모 표 직전 블록이 표 캡션이면 그 번호를. 없으면 빈 문자열.

    패스 4 가 캡션을 표 위로 올리고 `caption` 으로 표시해 둔 것을 쓴다. 번호를
    만들어내지 않는다 — 캡션이 없으면 순번만으로 이름을 짓는다.
    """
    if not isinstance(block, model.Paragraph) or block.caption != CAPTION_TABLE:
        return ""
    found = _PARENT_NUMBER.match(block.text.strip())
    return found.group(1) if found else ""


def _text_of(cell: model.Cell) -> str:
    """셀의 문단 텍스트만 이어 붙인다. 안에 표가 있어도 들어가지 않는다."""
    return " ".join(block.text.strip() for block in cell.blocks
                    if isinstance(block, model.Paragraph)
                    and block.text.strip())


def _context(table: model.Table, row: int, column: int) -> List[str]:
    """꺼낸 표가 부모의 어느 자리였는지 — 행 라벨과 열 머리글.

    둘을 **모두** 적는다. 하나만 적으면 행과 열의 역할이 전치된 표에서 자리를
    잃는다. 자기 자신이 라벨 자리인 경우(첫 열의 표, 첫 행의 표)는 같은 말을 두
    번 하는 셈이므로 뺀다.
    """
    out = []
    if column > 0:
        label = _text_of(table.rows[row][0])
        if label:
            out.append(label)
    if row > 0 and column < len(table.rows[0]):
        header = _text_of(table.rows[0][column])
        if header:
            out.append(header)
    return out


def _name(number: str, sequence: int) -> str:
    """부모 번호가 있으면 `6-1`, 없으면 `1`. 캡션과 참조가 같은 값을 써야 한다."""
    return "%s-%d" % (number, sequence) if number else str(sequence)


def _caption(number: str, sequence: int,
             context: List[str]) -> model.Paragraph:
    """`**중첩 표 6-1** (표 6 · 정기 점검 · 내용)` 문단을 만든다.

    식별자만 굵게 둔다. 뒤쪽 문맥까지 굵게 하면 캡션 전체가 강조로 보여 `#` 과
    표 구분행이 하는 구조 표시와 섞인다.

    문맥을 **반드시 적는다.** 식별자만으로는 임베딩에 실릴 의미가 없어
    `체결부 토크 기준` 같은 질의가 이 청크에 닿지 못한다. 포인터를 따라가는
    것은 검색 **뒤**에 오는 조립 단계의 일이다.
    """
    name = IDENTIFIER % _name(number, sequence)
    parts = ([("표 %s" % number)] if number else []) + context
    inlines: Tuple[model.Inline, ...] = (model.Run(text=name, bold=True),)
    if parts:
        inlines += (model.Run(
            text=CONTEXT_OPEN + CONTEXT_JOIN.join(parts) + CONTEXT_CLOSE),)
    return model.Paragraph(inlines=inlines)


def _with_reference(cell: model.Cell, name: str) -> model.Cell:
    """셀에서 표를 빼고 **마지막 글 있는 문단**에 참조를 덧붙인다.

    원래 문장을 참조로 바꿔치지 않는다 — 그러면 바깥 표의 그 행이 검색에서
    의미를 잃는다. 참조는 덧붙이는 것이다.

    "마지막"이 아니라 "마지막 **글 있는**" 문단이어야 한다. 셀 끝에 빈 문단이
    남아 있으면 참조가 보이지 않는 자리에 붙는다.
    """
    blocks = [b for b in cell.blocks if not isinstance(b, model.Table)]
    target = -1
    for index, block in enumerate(blocks):
        if isinstance(block, model.Paragraph) and block.text.strip():
            target = index
    if target < 0:
        blocks.append(model.Paragraph(
            inlines=(model.Run(text=(REFERENCE % name).strip()),)))
    else:
        para = blocks[target]
        blocks[target] = dataclasses.replace(
            para, inlines=para.inlines + (model.Run(text=REFERENCE % name),))
    return dataclasses.replace(cell, blocks=tuple(blocks))


def _hoist_once(doc: model.Document) -> Tuple[model.Document, bool]:
    """최상위 표를 한 번 훑어 셀 안의 표를 꺼낸다. 변화가 있었는지 함께 돌려준다."""
    out: List[model.Block] = []
    changed = False
    for index, block in enumerate(doc.blocks):
        if not isinstance(block, model.Table):
            out.append(block)
            continue

        number = _parent_number(doc.blocks[index - 1] if index else None)
        rows = [list(row) for row in block.rows]
        hoisted: List[model.Block] = []
        sequence = 0
        for r, row in enumerate(rows):
            for c, cell in enumerate(row):
                inner = [b for b in cell.blocks if isinstance(b, model.Table)]
                if not inner:
                    continue

                updated = cell
                pending: List[model.Block] = []
                start = sequence
                for nested in inner:
                    sequence += 1
                    pending.append(_caption(number, sequence,
                                            _context(block, r, c)))
                    pending.append(nested)
                    updated = _with_reference(updated,
                                              _name(number, sequence))

                if any(isinstance(b, model.Table) for b in updated.blocks):
                    # 셀에서 표가 빠지지 않았다 — **진전이 없으면 손대지 않는다.**
                    # 꺼내 두고 셀을 그대로 남기면 다음 바퀴가 같은 표를 또
                    # 꺼내 `while` 이 영원히 돈다.
                    sequence = start
                    continue

                rows[r][c] = updated
                hoisted.extend(pending)
                changed = True

        if not hoisted:
            out.append(block)
            continue
        out.append(dataclasses.replace(
            block, rows=tuple(tuple(row) for row in rows)))
        out.extend(hoisted)
    return dataclasses.replace(doc, blocks=tuple(out)), changed


def hoist_nested_tables(doc: model.Document) -> model.Document:
    """패스 15 — 셀 안의 표를 부모 직후로 꺼낸다 (RQ-NM-16).

    GFM 파이프 표에 중첩 문법이 없으므로 셀에 두면 한 줄로 뭉개진다. 꺼내서
    **독립 표**로 만들고, 셀에는 참조만 덧붙인다. 꺼낸 표에는 부모 번호·행
    라벨·열 머리글을 적은 캡션을 붙여 **청크 하나로 자립**하게 한다.

    **패스 4·5 뒤에 둔다.** 부모 캡션이 표 위로 올라오고 표시를 받은 뒤여야 그
    번호를 읽을 자리가 정해진다.

    **패스 10 앞에 둔다.** 패스 10 은 최상위 블록만 보므로, 중첩 표가 최상위로
    올라온 뒤에야 그 헤더 행의 균일한 굵게를 지울 수 있다. 뒤에 두면
    `| **나사** | **토크** |` 가 남는다.

    중첩이 남지 않을 때까지 반복한다 — 한 번만 돌면 2단 중첩의 안쪽 표가 꺼낸
    표의 셀에 그대로 남는다.
    """
    while True:
        doc, changed = _hoist_once(doc)
        if not changed:
            return doc
