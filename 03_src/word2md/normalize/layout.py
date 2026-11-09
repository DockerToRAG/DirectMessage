"""패스 3·14 — 표의 포장 해체.

둘 다 "표 모양 → 블록 흐름" 정책이라 한 모듈에 두고 `_column_major` 를
공유한다. 근거는 다르다 — 패스 3 은 **테두리**를, 패스 14 는 **격자 모양**을
본다.
"""

from __future__ import annotations

import dataclasses

from .. import model


def _column_major(table: model.Table):
    """배치용 표의 셀 블록을 **열 우선**으로 돌려준다.

    배치용 표의 한 열이 그림 하나(이미지와 그 아래 캡션)를 담는 배치 단위이기
    때문이다. 행 우선으로 펼치면 `IMG3, IMG4, 캡션3, 캡션4` 가 되어 그림과 캡션이
    떨어진다. 1행 N열과 N행 1열에서는 두 방식이 같다.
    """
    width = max((len(row) for row in table.rows), default=0)
    for index in range(width):
        for row in table.rows:
            if index < len(row):
                for block in row[index].blocks:
                    yield block


def _is_degenerate(table: model.Table) -> bool:
    """셀이 하나뿐인 표인지 본다. 행도 열도 관계가 없는 유일한 모양이다.

    **1행 N열과 N행 1열은 포함하지 않는다.** 둘은 한쪽 방향의 관계가 남아 있고,
    벗기면 그 관계를 잃는다.

    - `| 항목 | 값 |` 은 행 관계가 없지만 **열 관계(필드 짝)가 있다.** 벗기면
      `항목` 과 `값` 이 별개 블록이 되어 짝이 깨진다 — AGENTS.md §4 가 경고하는
      "의미가 뒤섞인다"가 바로 이것이다
    - N행 1열은 테두리 선언이 데이터 표라는 증거일 수 있다

    두 모양의 판별은 테두리와 셀 내용을 함께 봐야 하므로 패스 3 소관으로 남긴다.

    행이 없는 표는 담은 것이 없으므로 참으로 본다 — 벗기면 그대로 사라진다.
    """
    return all(len(row) == 1 for row in table.rows) and len(table.rows) <= 1


def unwrap_degenerate_tables(doc: model.Document) -> model.Document:
    """패스 14 — 셀이 하나뿐인 표의 포장을 벗긴다 (RQ-NM-15).

    행도 열도 관계가 없으므로 표를 벗겨도 **잃는 정보가 없다.** 그래서 주의
    박스인지 데이터인지 판별할 필요가 없고, **테두리를 보지 않는다.**

    테두리를 보면 놓친다. 실측: `L2_complex_spec @77` 이 `tblStyle=71`(테두리
    있음)인 1×1 주의 박스다. 표로 남은 탓에 패스 4 의 `after_is_table` 이 참이
    되어, 그 앞 표의 캡션이 "이미 어떤 표의 위"로 오판되고 위로 올라가지 못했다.

    **패스 12 앞에 둔다.** 판정의 단위는 펼친 격자가 아니라 **선언된 셀**이다.
    `gridSpan` 으로 표 전폭을 차지하는 셀 하나짜리 주의 박스는, 펼친 뒤에는
    1행 N열로 보여 퇴화 판정을 받지 못한다. 그러면 패스 12 가 복제한 자리마다
    같은 문장이 들어가 한 행에 N번 반복된다 — 표를 남기는 것보다 나쁘다.

    펼치기 전에 보아도 `4×[1,1,2,2]` 같은 섞인 표는 안전하다. 술어에 "행이
    하나 이하"가 있어서 여러 행인 표는 어느 시점에 보아도 퇴화가 아니다.

    **패스 4 앞에 둔다.** 위에 적은 캡션 오판을 막으려면 캡션 패스가 보기 전에
    포장이 벗겨져 있어야 한다.

    최상위 블록만 본다 (패스 3 과 같은 범위). 셀 안쪽은 패스 15 가 꺼낸 뒤에야
    최상위가 되는데 그때는 이 패스가 이미 지나갔다.
    """
    out = []
    for block in doc.blocks:
        if isinstance(block, model.Table) and _is_degenerate(block):
            out.extend(_column_major(block))
        else:
            out.append(block)
    return dataclasses.replace(doc, blocks=tuple(out))


def flatten_layout_tables(doc: model.Document) -> model.Document:
    """패스 3 — 배치용 표를 해체한다 (F20, F21).

    테두리가 전부 없는 표는 데이터가 아니라 **배치 수단**이다. 표로 내보내면
    `| ![](a.png) | ![](b.png) |` 가 되어 청킹에서 두 그림이 한 덩어리로 묶이고
    임베딩에서도 의미 없는 토큰이 섞인다. RAG 전처리기에서 손해가 큰 지점이고,
    기존 엔진 3종이 전원 틀렸다.

    표 안의 표는 다루지 않는다 (Layer 2 소관).
    """
    out = []
    for block in doc.blocks:
        if isinstance(block, model.Table) and block.borderless:
            out.extend(_column_major(block))
        else:
            out.append(block)
    return dataclasses.replace(doc, blocks=tuple(out))
