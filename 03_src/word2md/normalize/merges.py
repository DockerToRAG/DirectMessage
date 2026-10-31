"""패스 12 — 병합 셀을 격자로 펼친다."""

from __future__ import annotations

import dataclasses
from typing import List, Tuple

from .. import model


def _expand_row(row: Tuple[model.Cell, ...],
                above: List[model.Cell]) -> List[model.Cell]:
    """한 행을 격자 자리마다 셀 하나로 펼친다.

    `colspan` 은 자리를 복제하고, `merged` 는 같은 열의 위 셀 내용을 끌어온다.
    첫 행이 `merged` 인 모순된 문서에서는 끌어올 것이 없으므로 그대로 둔다.
    """
    out: List[model.Cell] = []
    for cell in row:
        source = cell
        if cell.merged and len(out) < len(above):
            source = above[len(out)]
        plain = dataclasses.replace(source, colspan=1, merged=False)
        out.extend([plain] * max(cell.colspan, 1))
    return out


def _expand_table(table: model.Table) -> model.Table:
    rows: List[Tuple[model.Cell, ...]] = []
    previous: List[model.Cell] = []
    for row in table.rows:
        expanded = _expand_row(row, previous)
        rows.append(tuple(expanded))
        previous = expanded
    width = max((len(row) for row in rows), default=0)
    padded = tuple(row + (model.Cell(),) * (width - len(row)) for row in rows)
    return dataclasses.replace(table, rows=padded)


def _walk(blocks: Tuple[model.Block, ...]) -> Tuple[model.Block, ...]:
    out = []
    for block in blocks:
        if not isinstance(block, model.Table):
            out.append(block)
            continue
        rows = tuple(
            tuple(dataclasses.replace(cell, blocks=_walk(cell.blocks))
                  for cell in row)
            for row in block.rows)
        out.append(_expand_table(dataclasses.replace(block, rows=rows)))
    return tuple(out)


def expand_merged_cells(doc: model.Document) -> model.Document:
    """패스 12 — 병합 셀을 격자로 펼친다 (RQ-NM-13).

    GFM 파이프 표에 병합 문법이 없다. 선택지는 **복제**, 빈 칸, HTML 표 셋이고
    복제를 쓴다 — 행 하나가 자립적인 레코드가 되어, 청크에 그 행만 들어가도 병합된
    키 값이 함께 간다. 빈 칸은 키를 잃고, HTML 표는 `RQ-WR-04` 위반이며 채점기가
    모델링하지 못한다.

    사람이 읽을 때 "값이 여러 개인 것처럼" 보이는 손해가 있다. 그러나 AGENTS.md §1
    이 사람 열람용 아카이브를 비대상으로 명시하므로 이 상충은 정리된다 — 기준은
    청킹과 임베딩이다.

    펼친 뒤 `colspan=1`·`merged=False` 로 되돌린다. 같은 사실을 두 번 표현하면 다시
    펼칠 때 또 늘어나 멱등성(RQ-NM-10)이 깨진다. 작성기는 병합을 모르는 평평한
    격자만 보게 되므로 손댈 것이 없다.

    셀 안의 표도 펼친다 — 중첩이 병합을 숨기면 안 된다.

    표 관련 패스보다 **앞**에 둔다. 뒤 패스와 작성기가 직사각형 격자를 전제하기
    때문이다.
    """
    return dataclasses.replace(doc, blocks=_walk(doc.blocks))
