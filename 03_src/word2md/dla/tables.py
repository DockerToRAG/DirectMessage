# -*- coding: utf-8 -*-
"""표 분류 라벨. **분류만 한다.** 해체와 승격은 정규화 층의 일이다.

## 판정 순서

    R_eff = 1                      →  degenerate_row   퇴화. 구조에서 바로 나옴
    글자 있는 행 = 1                 →  degenerate_row   퇴화. 빈 행은 상대가 아니다
    C_eff = 1 ∧ R_eff ≥ 2          →  degenerate_col   퇴화
    모든 열에 그림 또는 차트            →  grid             배치용 격자
    최대 셀 > 나머지 합 ∧ 문단 2+      →  abstract         격자가 한 절을 포장
    구분자 열 ∧ 관계 신호 없음          →  key_value        키-값 정렬 표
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
import unicodedata
from typing import Optional, Tuple

from .. import ir0
from .stats import header_row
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


# 이 규칙이 **어느 픽스처를 보고 만들어졌는가.** `captions.TUNED_ON` 과 같은
# 뜻이고, `04_check/labels.py` 가 세 모듈의 것을 한자리에 모아 출력한다 —
# 한 픽스처가 여러 규칙의 근거로 올라오면 그것이 **보여야** 한다.
TUNED_ON = {
    # 글자 없는 행이 있는 표. 새로 걸리는 것은 결재란 하나다 (D-14)
    "filled_rows": ("sample body[1]",),
    # 구분자 열이 있는 표제부. 코퍼스 전체 1 건 (D-17)
    "separator_column": ("sample body[3]",),
}


def _wordy(text: str) -> bool:
    """유니코드 일반 범주 `L*`(글자) 또는 `N*`(수)가 하나라도 있는가.

    **기호를 나열하지 않는다.** `:` 든 `·` 든 `-` 든 범주로 가른다 — 목록을
    적으면 그 목록이 자란다. 문서가 쓰는 기호를 우리가 다 알 수 없다.
    """
    return any(unicodedata.category(ch)[0] in ("L", "N") for ch in text)


def _separator_cell(text: str) -> bool:
    """구분자 셀 — 비어 있지 않고 글자도 수도 없다."""
    body = text.strip()
    return bool(body) and not _wordy(body)


def _cell_text(table: ir0.Table, row: int, col: int) -> str:
    cells = table.rows[row].cells
    return _text(cells[col].blocks).strip() if col < len(cells) else ""


def _is_separator_column(table: ir0.Table, col: int) -> bool:
    """한 열이 **구분자 열**인가. 조건 (1) — 완화 + 짝 (D-17).

        완화    비어 있지 않은 칸이 **모두** 구분자 셀
        짝      모든 행에서  구분자 칸이 찼다  ⟺  왼쪽 키 칸이 찼다

    **완화만으로는 안 된다.** 비어 있지 않은 칸이 하나뿐인 열은 "그 칸이 전부
    구분자" 가 자동으로 참이어서, **거의 빈 열에 기호 하나**만 있어도 걸린다.
    짝 조건은 구분자가 키와 **같이 차고 같이 빈다**는 것을 요구해 그것을
    가른다.

    **엄격하게 읽으면 대상이 0 건이 된다.** 표제부의 값이 다음 행으로 이어지는
    행(`sample body[3] r3` — 영문 제목)은 키도 구분자도 없다. "모든 행이 구분자
    셀" 은 그 한 칸 때문에 깨진다.
    """
    if col == 0:
        return False                      # 왼쪽에 키 칸이 없다
    filled = False
    for row in range(len(table.rows)):
        here = _cell_text(table, row, col)
        left = _cell_text(table, row, col - 1)
        if bool(here) != bool(left):
            return False                  # 짝이 깨졌다
        if here:
            if not _separator_cell(here):
                return False
            filled = True
    return filled


def separator_column(table: ir0.Table) -> Optional[int]:
    """구분자 열의 번호. 없으면 `None`. 조건 (1)∧(2)∧(3) 전부 (D-17).

        (2)  양옆이 비구분자 열인 **내부 열**
        (3)  관계 신호 (a) `tblHeader` 선언 · (b) 첫 행 서식 대비가 **모두 거짓**

    (3)이 참이면 **머리행이 있는 표**다. 머리행은 열이 뜻을 가진다는 선언이고,
    그런 표를 풀면 행·열 관계가 사라진다. 그래서 신호가 있으면 손대지 않는다.

    (2)가 필요한 이유: 양옆 중 하나가 또 구분자 열이면 키-값 모양이 아니다.
    맨 왼쪽·맨 오른쪽 열도 뺀다 — 가를 두 쪽이 없다.

    **번호가 작은 것을 돌려준다** (결정성). 구분자 열이 둘인 표는 코퍼스에
    없다.
    """
    width = max((len(row.cells) for row in table.rows), default=0)
    if width < 3 or header_row(table):
        return None
    for col in range(1, width - 1):
        if not _is_separator_column(table, col):
            continue
        if _is_separator_column(table, col - 1) \
                or _is_separator_column(table, col + 1):
            continue
        return col
    return None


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
        elif separator_column(table) is not None:
            kind, source, why = ("key_value", "inferred",
                                 "구분자 열 c%d" % separator_column(table))
        else:
            kind, source, why = "data", "inferred", "증거 없음"
        found.append(TableLabel(path=site.path, kind=kind, source=source,
                                evidence=why, rows=rows, cols=cols))
    return tuple(found)
