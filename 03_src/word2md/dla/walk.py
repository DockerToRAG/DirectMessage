# -*- coding: utf-8 -*-
"""문단 순회. **경로를 함께 낸다.**

DLA 패스는 대상을 경로로 가리키므로 순회가 경로 생성까지 맡는다. 표 안인지
여부도 여기서 알려준다 — 표 셀 안의 문단은 본문 통계에서 빼야 하고, 그 판단을
패스마다 되풀이하면 어긋난다.
"""

from __future__ import annotations

import dataclasses
from typing import Iterator, Tuple

from .. import ir0


@dataclasses.dataclass(frozen=True)
class Site:
    """문단 하나와 그 자리."""

    para: ir0.Paragraph
    path: str
    in_table: bool

    @property
    def text(self) -> str:
        return self.para.text


def _walk(blocks, path: str, in_table: bool) -> Iterator[Site]:
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Paragraph):
            yield Site(para=block, path=here, in_table=in_table)
        elif isinstance(block, ir0.Table):
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _walk(cell.blocks, "%s.r%dc%d" % (here, r, c),
                                    True)
        elif isinstance(block, ir0.Sdt):
            yield from _walk(block.blocks, here + "sdt", in_table)


def paragraphs(doc: ir0.Document) -> Tuple[Site, ...]:
    """본문의 모든 문단을 문서 순서로 낸다. 표 안과 `sdt` 안을 포함한다."""
    return tuple(_walk(doc.body, "body", False))
