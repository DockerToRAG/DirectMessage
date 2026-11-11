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


@dataclasses.dataclass(frozen=True)
class TableSite:
    """표 하나와 그 자리."""

    table: ir0.Table
    path: str
    nested: bool                 # 다른 표의 셀 안인가


def _walk_tables(blocks, path: str, nested: bool) -> Iterator[TableSite]:
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Table):
            yield TableSite(table=block, path=here, nested=nested)
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _walk_tables(cell.blocks,
                                            "%s.r%dc%d" % (here, r, c), True)
        elif isinstance(block, ir0.Sdt):
            yield from _walk_tables(block.blocks, here + "sdt", nested)


def tables(doc: ir0.Document) -> Tuple[TableSite, ...]:
    """본문의 모든 표를 문서 순서로 낸다. 중첩 표를 포함한다.

    경로는 `paragraphs` 와 같은 규칙이므로 두 라벨을 같은 자리에서 맞춰 볼 수
    있다 — 표 `body[75]` 의 셀 안 문단은 `body[75].r2c1[0]` 이다.
    """
    return tuple(_walk_tables(doc.body, "body", False))
