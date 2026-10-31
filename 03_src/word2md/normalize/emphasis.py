"""패스 10 — 구조가 중복 표시하는 강조 제거."""

from __future__ import annotations

import dataclasses
from typing import Tuple

from .. import model


def _uniform_marks(paragraphs) -> Tuple[bool, bool]:
    """여러 문단에 걸쳐 강조가 균일한지 본다. `(굵게, 기울임)` 을 돌려준다.

    텍스트가 빈 런은 세지 않는다. 보이는 것이 없는 런의 서식을 저자의 의도로 볼
    수는 없다.
    """
    runs = [item for para in paragraphs for item in para.inlines
            if isinstance(item, model.Run) and item.text]
    if not runs:
        return (False, False)
    return (all(run.bold for run in runs), all(run.italic for run in runs))


def _without_marks(inlines: Tuple[model.Inline, ...], bold: bool,
                   italic: bool) -> Tuple[model.Inline, ...]:
    """켜진 쪽만 끈다. 끄지 않는 쪽의 값은 그대로 둔다."""
    return tuple(
        dataclasses.replace(item, bold=item.bold and not bold,
                            italic=item.italic and not italic)
        if isinstance(item, model.Run) else item
        for item in inlines)


def _plain_paragraph(para: model.Paragraph) -> model.Paragraph:
    bold, italic = _uniform_marks([para])
    if not (bold or italic):
        return para
    return dataclasses.replace(
        para, inlines=_without_marks(para.inlines, bold, italic))


def _plain_header_row(table: model.Table) -> model.Table:
    """첫 행의 균일한 강조를 끈다. 둘째 행 이후는 내용이므로 건드리지 않는다.

    균일 판정은 헤더 행 **전체**를 한 단위로 본다. 셀마다 따로 보면 한 열만 굵은
    표에서 그 열이 혼자 평문이 되어 열 사이가 엇갈린다.
    """
    if not table.rows:
        return table
    header = table.rows[0]
    bold, italic = _uniform_marks(
        [block for cell in header for block in cell.blocks
         if isinstance(block, model.Paragraph)])
    if not (bold or italic):
        return table
    row = tuple(
        dataclasses.replace(cell, blocks=tuple(
            dataclasses.replace(
                block, inlines=_without_marks(block.inlines, bold, italic))
            if isinstance(block, model.Paragraph) else block
            for block in cell.blocks))
        for cell in header)
    return dataclasses.replace(table, rows=(row,) + table.rows[1:])


def drop_structural_emphasis(doc: model.Document) -> model.Document:
    """패스 10 — 구조가 이미 표시하는 강조를 지운다 (RQ-NM-11).

    `#` 과 `>` 와 표 구분행은 그 자체로 강조를 나타내므로 `# **제목**` 이나
    `| **약어** |` 은 같은 것을 두 번 쓴 것이다. 워드의 헤딩 스타일과 표 헤더
    행은 보통 굵게를 포함하고 인용으로 쓰인 문단은 기울임인 것이 보통이라,
    그대로 두면 전 헤딩·전 표·전 인용이 그렇게 나온다 (실측: 헤딩 15개, 표 6개).

    **균일한** 경우에만 지운다. 일부만 강조된 것은 저자의 의도다.

    작성기가 아니라 패스에 둔다. 거울상 정책인 표 캡션 서식이 패스 5 에 있으므로
    같은 종류의 판단을 두 계층에 나누지 않는다 (AGENTS.md 4: 작성기는 구조를
    바꾸지 않고 들어온 것을 쓴다).

    `tree.map_blocks` 를 쓰지 않고 **최상위 블록만** 본다. 구조 표시가 생기는
    자리가 최상위뿐이기 때문이다 — 셀 안의 문단은 한 줄로 합쳐지므로 그 자리에는
    `#` 도 구분행도 없고, 강조를 떼면 대신 표시해 주는 것이 없다.

    패스 9 뒤에 와야 한다. 균일 판정이 빈 런을 세지 않으므로, 공백뿐인 런이
    아직 남아 있으면 그 런의 서식이 판정을 흔든다.

    **캡션 문단은 제외한다.** 캡션의 강조는 구조가 표시하는 것이 아니라 규약이
    지정한 서식이고(표는 굵게, 그림은 기울임) 패스 5 가 이미 정했다. 들여쓴
    캡션은 패스 8 이 인용으로 승격하므로 `quote` 만 보면 패스 5 의 결과를
    되돌려 F14 가 깨진다.
    """
    out = []
    for block in doc.blocks:
        if isinstance(block, model.Table):
            out.append(_plain_header_row(block))
        elif (block.level or block.quote) and not block.caption:
            out.append(_plain_paragraph(block))
        else:
            out.append(block)
    return dataclasses.replace(doc, blocks=tuple(out))
