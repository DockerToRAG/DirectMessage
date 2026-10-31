"""패스 8 — 들여쓴 문단의 인용 승격."""

from __future__ import annotations

import dataclasses

from .. import model
from .tree import map_blocks


def promote_quotes(doc: model.Document) -> model.Document:
    """패스 8 — 들여쓴 문단을 인용으로 승격한다 (F26).

    목록은 들여쓰기가 번호 정의에서 오므로 제외한다. 헤딩도 제외한다 — 패스 0 이
    먼저 돌아 `level` 이 채워져 있어 조건을 걸 수 있고, 들여쓴 헤딩이 인용이 되면
    구조가 깨진다.
    """
    def promote(para: model.Paragraph) -> model.Paragraph:
        if para.indent.emu <= 0 or para.list_id or para.level:
            return para
        return dataclasses.replace(para, quote=True)

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, promote))
