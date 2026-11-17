# -*- coding: utf-8 -*-
"""표 분류 라벨. **분류만 한다.** 해체와 승격은 정규화 층의 일이다.

## 판정 순서

    R_eff = 1                      →  degenerate_row   퇴화. 구조에서 바로 나옴
    글자 있는 행 = 1                 →  degenerate_row   퇴화. 빈 행은 상대가 아니다
    C_eff = 1 ∧ R_eff ≥ 2          →  degenerate_col   퇴화
    모든 열에 그림 또는 차트            →  grid             배치용 격자
    최대 셀 > 나머지 합 ∧ 문단 2+      →  abstract         격자가 한 절을 포장
    그 외                           →  data             표로 남는다

퇴화를 먼저 보는 이유는 **그 분기에서는 판정이 필요 없기 때문**이다. 행이
하나거나 열이 하나면 행·열 관계가 없으므로 포장을 벗겨도 잃는 정보가 없다.
실측: 정답지 네 문서에서 해체되는 레이아웃 표 5개 중 **4개가 여기서 걸린다.**
남은 하나(`L1_naive_spec @44`, 2×2 이미지 격자)만 내용 증거가 필요하다.

## 상수가 없다

세 증거가 전부 **표 안에서의 비교**다.

    모든 열에 그림/차트     열마다 `Drawing` 또는 `Chart` 가 있는가 — 불리언
    최대 셀 > 나머지 합    같은 표 안의 엄격 비교
    문단 2+               셀에 문단이 둘 이상인가 — 불리언

실측 마진: 어려운 분기에서 `최대 셀 / 나머지 합` 이 데이터 표 21개는 최대
0.653, 추상 표(`sample @5`)는 7.676 이다. **그 사이 11.8배가 비어 있다.**

견주는 대상이 중요하다. 같은 양을 **문서 본문 문단 중위길이**와 견주면 데이터
표 21개 중 3개가 오탐이 된다(`L1_naive @13` · `L2_complex @49` · `@75`).
표 안에서 견주면 0개다 — 표의 일은 셀을 서로 관계 짓는 것인데, 한 셀이 나머지
전부보다 무거우면 관계가 없다.

`문단 2+` 를 AND 로 겹치는 이유는 **거의 빈 표에서 비율이 잡음이기 때문**이다.
실측: `sample @1`(결재란)이 최대 4자 · 나머지 4자로 비율이 정확히 1.000 이다.
엄격 비교라 걸리지 않지만 경계에 붙어 있고, 글자 하나로 뒤집힌다.

## 그림 요소에 차트가 들어간다

**`Chart` 를 빼면 회귀한다.** 차트를 `ir0.Chart` 로 따로 담기 전에는 빈
`Drawing` 이어서 이 증거에 걸렸는데, 별 타입으로 옮긴 뒤
`04_원가_에너지_분석` 의 2×2 차트 격자가 `data` 로 떨어졌다:

    body[3]   data   2x2  증거 없음
       r0c0 '원가 구성(백만원)'   r0c1 '에너지원별 사용량(TOE)'    ← 글자 머리행
       r1c0 Chart              r1c1 Chart

**담는 자리를 바꾸면 읽는 자리도 따라가야 한다.** `roundtrip.py` 는 이것을 잡지
못한다 — 차트는 전사되어 있고 개수도 맞다. `04_check/tables.py` 도 못 잡는다 —
그 문서에 정답지가 없다. 그래서 이 주석을 남긴다.

## 장식 아이콘을 걸러내지 않는다

어려운 분기 27개 중 **이미지를 가진 표가 하나뿐**이고(`@44`), 나머지 26개는
이미지가 0개다. 그래서 장식 판정(두 변 40px 미만)을 넣어도 걸러낼 대상이
없다. 필요한 문서를 만나면 그때 넣는다 — 지금 넣으면 쓰이지 않는 분기가 되고,
그것이 나중에 뭔가 틀렸을 때 손대어 맞추는 자리가 된다.
"""

from __future__ import annotations

import dataclasses
from typing import Tuple

from .. import ir0
from .walk import TableSite


@dataclasses.dataclass(frozen=True)
class TableLabel:
    """표 하나에 붙은 분류 라벨."""

    path: str
    kind: str          # degenerate_row | degenerate_col | grid | abstract | data
    source: str        # structural | inferred
    evidence: str
    rows: int = 0      # R_eff
    cols: int = 0      # C_eff


def _text(blocks) -> str:
    out = []
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    out.append(_text(cell.blocks))
        elif isinstance(block, ir0.Sdt):
            out.append(_text(block.blocks))
    return "".join(out)


# 배치용 격자의 증거가 되는 그림 요소. **`Chart` 를 빼면 회귀한다** — 차트를
# `ir0.Chart` 로 따로 담기 전에는 빈 `Drawing` 이어서 이 증거에 걸렸는데,
# 별 타입으로 옮긴 뒤 `04_원가_에너지_분석` 의 2×2 차트 격자가 `data` 로
# 떨어졌다 (`증거 없음`). 담는 자리를 바꾸면 읽는 자리도 따라가야 한다.
_PICTURES = (ir0.Drawing, ir0.Chart)


def _has_picture(blocks) -> bool:
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(i, _PICTURES) for i in block.inlines):
                return True
        elif isinstance(block, ir0.Sdt):
            if _has_picture(block.blocks):
                return True
    return False


def _paragraphs(cell: ir0.Cell) -> int:
    """셀에 **직접** 담긴 글자 있는 문단의 수."""
    return sum(1 for block in cell.blocks
               if isinstance(block, ir0.Paragraph) and block.text.strip())


def dimensions(table: ir0.Table) -> Tuple[int, int]:
    """실효 행·열. 병합을 푼 뒤의 격자에서 센다.

    `R_eff` 는 `vMerge=continue` 만으로 이뤄진 행을 빼고 센다 — 그 행은 새
    내용을 담지 않는다. `C_eff` 는 행별 셀 수의 최대이므로 `gridSpan` 으로
    전폭을 덮은 행은 1 로 센다.
    """
    rows = sum(1 for row in table.rows
               if not row.cells
               or any(cell.v_merge != "continue" for cell in row.cells))
    cols = max((len(row.cells) for row in table.rows), default=0)
    return rows, cols


def filled_rows(table: ir0.Table) -> int:
    """**내용이 있는 행**의 수. 글자 **또는 그림·차트**다.

    빈 행은 관계를 맺을 상대가 아니다. 격자의 행 수가 2 여도 글자가 한 행에만
    있으면 행·열 관계가 없고, `R_eff = 1` 과 **같은 처지**다.

    실측: 이 조건에 걸리는 7 건 중 **6 건이 이미 해체 대상**이고(`grid` 2 ·
    `degenerate` 4) 새로 걸리는 것은 `sample body[1]`(결재란 2×3, 둘째 행이
    전부 빔) 하나다. 오탐 0.

    임계값이 아니다 — 세는 것뿐이다. "빈칸 비율 40% 미만" 같은 수치를 쓰지
    않는 이유가 그것이다.

    **글자만 세면 회귀한다.** 그림만 든 행은 글자가 없어 "빈 행" 으로 세어지고,
    2×2 이미지·차트 격자가 `grid` 대신 `degenerate_row` 가 된다. 그러면 D7b 의
    격자 규칙(`table/grid` 안에서만 같은 열 위 셀을 본다)이 걸리지 않아
    **캡션 귀속 2 건이 깨졌다** — 실측 `caption_of` 9/9 → 7/7.
    """
    return sum(1 for row in table.rows
               if any(_text(cell.blocks).strip() or _has_picture(cell.blocks)
                      for cell in row.cells))


def _all_columns_have_picture(table: ir0.Table) -> bool:
    width = max((len(row.cells) for row in table.rows), default=0)
    if not width:
        return False
    for index in range(width):
        if not any(index < len(row.cells)
                   and _has_picture(row.cells[index].blocks)
                   for row in table.rows):
            return False
    return True


def _one_cell_outweighs_rest(table: ir0.Table) -> bool:
    cells = [cell for row in table.rows for cell in row.cells]
    lengths = sorted((len(_text(cell.blocks).strip()) for cell in cells),
                     reverse=True)
    if len(lengths) < 2:
        return False                 # 셀이 하나면 비교할 나머지가 없다
    return lengths[0] > sum(lengths[1:])


def _holds_a_section(table: ir0.Table) -> bool:
    return any(_paragraphs(cell) >= 2
               for row in table.rows for cell in row.cells)


def classify(sites: Tuple[TableSite, ...]) -> Tuple[TableLabel, ...]:
    """표 라벨을 문서 순서로 낸다. 전역 통계를 쓰지 않는다 — 증거가 표 안에 있다."""
    found = []
    for site in sites:
        table = site.table
        rows, cols = dimensions(table)
        filled = filled_rows(table)
        if rows == 1:
            kind, source, why = "degenerate_row", "structural", "R_eff=1"
        elif filled == 1:
            kind, source, why = ("degenerate_row", "structural",
                                 "글자 있는 행=1")
        elif cols == 1 and rows >= 2:
            kind, source, why = "degenerate_col", "structural", "C_eff=1"
        elif _all_columns_have_picture(table):
            kind, source, why = "grid", "inferred", "모든 열에 그림 또는 차트"
        elif _one_cell_outweighs_rest(table) and _holds_a_section(table):
            kind, source, why = "abstract", "inferred", "최대 셀>나머지 합 ∧ 문단2+"
        else:
            kind, source, why = "data", "inferred", "증거 없음"
        found.append(TableLabel(path=site.path, kind=kind, source=source,
                                evidence=why, rows=rows, cols=cols))
    return tuple(found)
