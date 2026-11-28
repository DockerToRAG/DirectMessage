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
    # `02_docs/spec/ir1_schema.md` §4 의 컨테이너 종류.
    # body | cell | header | footer | footnotes | endnotes | comments
    container: str = "body"

    @property
    def text(self) -> str:
        return self.para.text


def _walk(blocks, path: str, in_table: bool,
          container: str) -> Iterator[Site]:
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Paragraph):
            yield Site(para=block, path=here, in_table=in_table,
                       container="cell" if in_table else container)
        elif isinstance(block, ir0.Table):
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _walk(cell.blocks, "%s.r%dc%d" % (here, r, c),
                                     True, container)
        elif isinstance(block, ir0.Sdt):
            yield from _walk(block.blocks, here + "sdt", in_table, container)


def paragraphs(doc: ir0.Document) -> Tuple[Site, ...]:
    """**본문**의 모든 문단을 문서 순서로. 표 안과 `sdt` 안을 포함한다.

    파트(머리말·꼬리말·각주·주석)는 넣지 않는다 — `parts()` 가 따로 낸다.
    제목·캡션·표 판정은 본문 흐름을 전제하는 규칙이고, 파트는 그 흐름 밖이다.
    """
    return tuple(_walk(doc.body, "body", False, "body"))


def parts(doc: ir0.Document) -> Tuple[Site, ...]:
    """**파트**의 모든 문단을 파트 순서로.

    경로에 파트 이름을 접두어로 둔다 — `word/header1.xml[0]`. 본문 경로
    (`body[0]`)와 섞이지 않게 하고, `container` 가 `Part.kind` 에서 온다.

    DLA 가 이것을 덮지 않으면 **머리말의 분류 표시가 라벨 없이 남는다** —
    frontmatter 추출이 그 값을 요구한다. 실측: 파트 15 개 · 문단 18 개.
    """
    out = []
    for part in doc.parts:
        out.extend(_walk(part.blocks, part.name, False, part.kind))
    return tuple(out)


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


def _walk_sdts(blocks, path: str):
    """블록 자리의 `w:sdt` 와 **그 안쪽 경로의 접두어**를 낸다.

    접두어가 `body[3]sdt` 면 그 안의 문단이 `body[3]sdt[0]` 이다 — `_walk`
    가 쓰는 규약과 같다. 두 벌로 적지 않으려고 같은 모듈에 둔다.
    """
    for index, block in enumerate(blocks):
        here = "%s[%d]" % (path, index)
        if isinstance(block, ir0.Table):
            for r, row in enumerate(block.rows):
                for c, cell in enumerate(row.cells):
                    yield from _walk_sdts(cell.blocks,
                                          "%s.r%dc%d" % (here, r, c))
        elif isinstance(block, ir0.Sdt):
            yield (here + "sdt", block)
            yield from _walk_sdts(block.blocks, here + "sdt")


def sdts(doc: ir0.Document) -> Tuple[Tuple[str, ir0.Sdt], ...]:
    """본문과 파트의 블록 자리 `w:sdt` 전부. 문서 순서다."""
    out = list(_walk_sdts(doc.body, "body"))
    for part in doc.parts:
        out.extend(_walk_sdts(part.blocks, part.name))
    return tuple(out)


def tables(doc: ir0.Document) -> Tuple[TableSite, ...]:
    """본문의 모든 표를 문서 순서로 낸다. 중첩 표를 포함한다.

    경로는 `paragraphs` 와 같은 규칙이므로 두 라벨을 같은 자리에서 맞춰 볼 수
    있다 — 표 `body[75]` 의 셀 안 문단은 `body[75].r2c1[0]` 이다.
    """
    return tuple(_walk_tables(doc.body, "body", False))
