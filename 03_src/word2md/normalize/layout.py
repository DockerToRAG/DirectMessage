"""패스 3·14·17 — 표의 판별과 포장 해체.

셋 다 "표 모양 → 블록 흐름" 정책이라 한 모듈에 두고 격자 순회를 공유한다.
책임은 나뉘어 있다.

  - 패스 17 `classify_tables` — Layout 이냐 Data 냐를 **판정**한다
  - 패스 3 `flatten_layout_tables` — 판정을 읽어 갈래별로 **해체**한다
  - 패스 14 `unwrap_degenerate_tables` — 셀이 하나뿐인 표의 포장을 벗긴다

패스 14 는 판정과 무관하다. 행도 열도 관계가 없는 모양이라 벗겨도 잃는 것이
없으므로 분류를 기다릴 이유가 없다.
"""

from __future__ import annotations

import dataclasses
import unicodedata
from typing import List

from .. import model
from .images import DECORATIVE_PX

# `Table.layout` 의 값. 빈 문자열은 데이터 표다.
LAYOUT_GRID = "grid"          # 열이 배치 단위 (이미지 + 그 아래 캡션)
LAYOUT_KEYVALUE = "keyvalue"  # 행이 레코드, 구두점 열이 조판 구분자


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


def _row_blocks(row) -> List[model.Block]:
    """`keyvalue` 의 한 행을 블록으로. 행이 레코드이므로 한 문단으로 묶는다.

    구두점 전용 셀은 앞 조각에 **공백 없이** 붙인다 — 조판에서 구분자가 왼쪽에
    붙는 관례다. 그 밖의 셀 사이에는 공백 한 칸을 넣는다.

    이미지와 셀 안의 표는 버리지 않는다. 결합은 평문에만 적용되고 나머지는
    같은 자리에 뒤따르는 블록으로 남긴다 — 조용한 데이터 손실을 만들지 않는다.
    """
    text = ""
    tail: List[model.Block] = []
    images: List[model.Inline] = []
    for cell in row:
        images.extend(_cell_images(cell))
        tail.extend(block for block in cell.blocks
                    if not isinstance(block, model.Paragraph))
        part = _cell_text(cell)
        if not part:
            continue
        if not text:
            text = part
        elif _is_punctuation(part):
            text += part
        else:
            text += " " + part
    inlines: List[model.Inline] = []
    if text:
        inlines.append(model.Run(text=text))
    inlines.extend(images)
    out: List[model.Block] = []
    if inlines:
        out.append(model.Paragraph(inlines=tuple(inlines)))
    out.extend(tail)
    return out


def flatten_layout_tables(doc: model.Document) -> model.Document:
    """패스 3 — 배치용 표를 갈래에 맞게 해체한다 (RQ-NM-03, F20, F21).

    배치용 표는 데이터가 아니라 **배치 수단**이다. 표로 내보내면
    `| ![](a.png) | ![](b.png) |` 가 되어 청킹에서 두 그림이 한 덩어리로 묶이고
    임베딩에서도 의미 없는 토큰이 섞인다. RAG 전처리기에서 손해가 큰 지점이고,
    기존 엔진 3종이 전원 틀렸다.

    **판별하지 않는다.** `Table.layout` 만 읽는다 (패스 17, RQ-NM-18). 여기서
    테두리를 다시 보면 같은 정책이 두 곳에 생기고, 배치 증거가 없는 무테두리
    데이터 표가 해체된다.

    갈래가 순회를 정한다.

      - `grid` — 열 우선. 한 열이 그림 하나(이미지 + 그 아래 캡션)를 담는
        배치 단위이므로, 행 우선이면 그림과 캡션이 떨어진다
      - `keyvalue` — 행 우선 + 행 결합. 한 행이 레코드이므로 라벨과 값을
        한 블록에 둔다

    **패스 12 앞에 둔다.** `expand_merged_cells` 가 `gridSpan` 셀을 복제하므로,
    뒤에 두면 전폭 셀이 열마다 한 번씩 출력된다. 실측: `sample.docx` 의
    Abstract 본문 1,500자가 통째로 두 번 나왔다.

    표 안의 표는 다루지 않는다 (패스 15 소관).
    """
    out: List[model.Block] = []
    for block in doc.blocks:
        if not isinstance(block, model.Table) or not block.layout:
            out.append(block)
            continue
        if block.layout == LAYOUT_KEYVALUE:
            for row in block.rows:
                out.extend(_row_blocks(row))
        else:
            out.extend(_column_major(block))
    return dataclasses.replace(doc, blocks=tuple(out))


def _cell_images(cell: model.Cell) -> List[model.Image]:
    """셀이 직접 담은 이미지. **셀 안의 표는 보지 않는다.**

    범위를 최상위 셀로 맞춘다 — 패스 3 도 최상위 블록만 본다. 중첩 표 안의
    이미지까지 세어야 할 문서를 아직 만나지 못했으므로 넓히지 않는다.
    """
    out = []
    for block in cell.blocks:
        if isinstance(block, model.Paragraph):
            out.extend(item for item in block.inlines
                       if isinstance(item, model.Image))
    return out


def _is_decorative(image: model.Image) -> bool:
    """패스 7 과 같은 기준이다. 상수를 복제하지 않고 가져다 쓴다 (RQ-NM-07)."""
    return (image.width.px < DECORATIVE_PX
            and image.height.px < DECORATIVE_PX)


def _cell_text(cell: model.Cell) -> str:
    """셀이 직접 담은 문단의 평문. 구분자 판정에만 쓴다."""
    parts = []
    for block in cell.blocks:
        if isinstance(block, model.Paragraph):
            text = block.text.strip()
            if text:
                parts.append(text)
    return " ".join(parts)


def _is_punctuation(text: str) -> bool:
    """구두점과 공백만으로 이루어졌는지.

    유니코드 범주 `P*` 를 쓴다 — 어휘집이 아니므로 언어에 의존하지 않는다.
    수학 기호(`Sm`, 예: `~`)는 포함하지 않는다. 범위 표의 `~` 열까지 구분자로
    보면 데이터를 잃을 수 있고, 그 판단을 뒷받침할 입력을 아직 보지 못했다.
    """
    return bool(text) and all(
        unicodedata.category(char).startswith("P") or char.isspace()
        for char in text)


def _grid_columns(table: model.Table) -> List[List[model.Cell]]:
    """격자를 렌더링한다 — 내용을 쓰지 않고 **점유**만 계산한다.

    `gridSpan` 이 덮는 열 전부에 그 셀을 넣는다. 이것을 하지 않으면 원시 셀 수가
    들쭉한 데이터 표를 배치용으로 오판한다. 실측: `L2_complex_spec` 표2 는 원시
    셀 수가 `[2,4,2,4,4,3]` 이지만 점유는 전 행 4 로 균일한 데이터 표다.

    격자 폭은 선언(`w:tblGrid`)이 아니라 **최대 점유**로 잡는다. 선언과 점유가
    어긋나는 문서에서도 실제로 쓰인 열만 보게 된다.
    """
    width = max((sum(max(cell.colspan, 1) for cell in row)
                 for row in table.rows), default=0)
    columns: List[List[model.Cell]] = [[] for _ in range(width)]
    for row in table.rows:
        index = 0
        for cell in row:
            span = max(cell.colspan, 1)
            for position in range(index, min(index + span, width)):
                columns[position].append(cell)
            index += span
    return columns


def _has_content_image(column: List[model.Cell]) -> bool:
    """이 열이 장식이 아닌 이미지를 하나 이상 담는지."""
    return any(not _is_decorative(image)
               for cell in column for image in _cell_images(cell))


def _classify(table: model.Table) -> str:
    """표 하나의 갈래. 빈 문자열이면 데이터 표다.

    **실효 테두리가 관문이다.** 테두리가 선언돼 있으면 배치 증거를 보지 않는다.
    두 방향의 오류를 적대적 입력으로 재어 보고 정했다 — 관문을 떼면 전폭 제목
    행·전폭 소계 행·셀 안의 사진을 가진 **테두리 데이터 표**가 해체되고, 관문을
    두면 테두리가 붙은 배치 표를 놓친다. AGENTS.md 4 가 둘의 우선을 정한다:
    "표가 사라지는 것보다 나쁘다 — 의미가 뒤섞인다."

    배치 증거는 둘 다 **축 전체**에 대한 조건이다. 존재 조건으로 두면 데이터
    표 하나에 섞인 사진이나 구분자를 배치 증거로 오인한다.
    """
    if not table.borderless:
        return ""
    columns = _grid_columns(table)
    if not columns:
        return ""
    if all(_has_content_image(column) for column in columns):
        return LAYOUT_GRID
    for column in columns:
        values = [text for text in (_cell_text(cell) for cell in column)
                  if text]
        if (len(values) >= 2 and len(set(values)) == 1
                and _is_punctuation(values[0])):
            return LAYOUT_KEYVALUE
    return ""


def classify_tables(doc: model.Document) -> model.Document:
    """패스 17 — Layout Table / Data Table 을 판별한다 (RQ-NM-18).

    **판정만 기록하고 블록은 바꾸지 않는다.** 해체와 순회는 패스 3 소관이다.
    둘을 나누는 이유는 판정의 근거(격자 점유)가 패스 12 에서 사라지기
    때문이다 — `expand_merged_cells` 가 `colspan=1` 로 되돌리므로 그 뒤에는
    `gridSpan` 이 있었다는 사실을 알 수 없다.

    그래서 **패스 12 앞**에 두어야 한다. 패스 3 도 같은 이유로 앞으로 옮겼다.

    최상위 블록만 본다 (패스 3 과 같은 범위).
    """
    blocks = tuple(
        dataclasses.replace(block, layout=_classify(block))
        if isinstance(block, model.Table) else block
        for block in doc.blocks)
    return dataclasses.replace(doc, blocks=blocks)
