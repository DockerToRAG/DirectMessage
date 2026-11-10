"""패스 12 — 병합 셀을 격자로 펼친다."""

from __future__ import annotations

import dataclasses
from typing import List, Tuple

from .. import model


def _expand_row(row: Tuple[model.Cell, ...], above: List[model.Cell],
                width: int) -> List[model.Cell]:
    """한 행을 격자 자리마다 셀 하나로 펼친다.

    `colspan` 은 자리를 복제하고, `merged` 는 같은 열의 위 셀 내용을 끌어온다.
    첫 행이 `merged` 인 모순된 문서에서는 끌어올 것이 없으므로 그대로 둔다.

    **전 열을 덮는 셀은 복제하지 않는다** (RQ-NM-13a). 복제의 근거가 "다른 열에
    다른 데이터가 있으니 복제가 행을 자립적으로 만든다"인데, 전폭 셀에는 그 형제가
    없다. 자리는 빈 칸으로 채워 격자 폭을 지킨다.

    1열 표에는 `and width > 1` 같은 방어가 필요 없다 — 폭이 1 이면 `span` 도
    1 이라 두 갈래가 같은 것을 낸다. 변이 검사로 동등함을 확인하고 지웠다.
    """
    out: List[model.Cell] = []
    for cell in row:
        source = cell
        if cell.merged and len(out) < len(above):
            source = above[len(out)]
        plain = dataclasses.replace(source, colspan=1, merged=False)
        span = max(cell.colspan, 1)
        if span == width:
            out.append(plain)
            out.extend([model.Cell()] * (span - 1))
        else:
            out.extend([plain] * span)
    return out


def _grid_width(table: model.Table) -> int:
    """선언된 점유로 잰 격자 폭. **펼치기 전**에 계산해야 한다.

    펼친 뒤의 셀 수로 재면 전폭 판정이 자기 자신을 참조하게 된다.
    """
    return max((sum(max(cell.colspan, 1) for cell in row)
                for row in table.rows), default=0)


def _expand_table(table: model.Table) -> model.Table:
    width = _grid_width(table)
    rows: List[Tuple[model.Cell, ...]] = []
    previous: List[model.Cell] = []
    for row in table.rows:
        expanded = _expand_row(row, previous, width)
        rows.append(tuple(expanded))
        previous = expanded
    full = max((len(row) for row in rows), default=0)
    padded = tuple(row + (model.Cell(),) * (full - len(row)) for row in rows)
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
