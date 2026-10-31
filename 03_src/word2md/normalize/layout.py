"""패스 3 — 배치용 표 해체."""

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
