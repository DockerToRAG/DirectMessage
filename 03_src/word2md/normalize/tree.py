"""패스가 공유하는 블록 순회.

패키지 내부용이다. `normalize/__init__.py` 가 다시 내보내지 않는다.
"""

from __future__ import annotations

import dataclasses
from typing import Tuple

from .. import model


def map_blocks(blocks: Tuple[model.Block, ...],
               apply_to_paragraph) -> Tuple[model.Block, ...]:
    """문단마다 `apply_to_paragraph` 를 적용한다. 표 셀 안쪽까지 들어간다.

    `None` 을 돌려주면 그 문단을 뺀다. 표 셀까지 들어가는 이유는 패스 3 이 셀
    내용을 본문 흐름으로 올리기 때문이다 — 셀 안에서 처리를 빼면 올라온 내용이
    정규화를 못 받은 상태로 남는다.
    """
    out = []
    for block in blocks:
        if isinstance(block, model.Table):
            rows = tuple(
                tuple(dataclasses.replace(
                    cell, blocks=map_blocks(cell.blocks, apply_to_paragraph))
                      for cell in row)
                for row in block.rows)
            out.append(dataclasses.replace(block, rows=rows))
            continue
        replaced = apply_to_paragraph(block)
        if replaced is not None:
            out.append(replaced)
    return tuple(out)
