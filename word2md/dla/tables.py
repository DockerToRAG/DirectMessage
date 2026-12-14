# -*- coding: utf-8 -*-
"""표 분류 라벨. **분류만 한다.** 해체와 승격은 정규화 층의 일이다.

## 판정 순서

    R_eff = 1                      →  degenerate_row   퇴화. 구조에서 바로 나옴
    C_eff = 1 ∧ R_eff ≥ 2          →  degenerate_col   퇴화
    모든 열에 그림 또는 차트            →  grid             배치용 격자
    구분자 열 ∧ 관계 신호 없음          →  key_value        키-값 정렬 표
    그 외                           →  data             표로 남는다

## `abstract` 판정을 없앴다 (D-28)

선언된 목적은 **"격자가 한 절을 포장"** 이었다. 그런데 이 분기는
`rows ≥ 2 ∧ cols ≥ 2` 일 때만 닿는다 — 한 절을 포장한 격자는 셀이
사실상 하나이므로 **앞 분기(1행·1열)에서 걸리고 여기까지 오지 않는다.**
구조적으로 목적에 닿을 수 없었다.

외부 299문서에서 41건 발화했고 **한 절 포장은 0건**, 키-값 표가 15건이다.
규칙의 근거는 우리 코퍼스의 표 하나(`sample body[5]`)였고 **그 표가 자기
자신이 키-값 표**다 (`Abstract :` → 산문, `Keywords :` → 목록). 규칙
이름이 `abstract` 인 것은 그 표에 그 낱말이 있었기 때문이다.

## `글자 있는 행=1` 규칙을 뺐다 (D-27)

전에는 규칙이 셋이었고 그중 하나가 **셀 글자를 읽었다.** 명세
(`02_docs/spec/ir1_schema.md` §퇴화)는 규칙을 둘만 적고 "이 판정은 셀
글자를 읽지 않고 테두리도 보지 않는다" 고 못 박았다 — **명세를 지키는
쪽으로 정했다.**

외부 300문서에서 그 규칙 **하나만으로** 퇴화가 된 표가 13건이고
**13/13 이 전부 빈 양식 표**였다 (머리글 행에 열 라벨, 본문 행은 빔).
해체하면 열 라벨이 문단으로 흩어져 격자 관계가 사라진다.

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

from .. import canon as _canon
from . import segments as _segments
from .. import ir0
from . import borders as _borders
from .stats import header_row
from .walk import TableSite


@dataclasses.dataclass(frozen=True)
class TableLabel:
    """표 하나에 붙은 분류 라벨."""

    path: str
    kind: str          # degenerate_row | degenerate_col | grid | key_value | data
    source: str        # structural | inferred
    evidence: str
    rows: int = 0      # R_eff
    cols: int = 0      # C_eff
    # 행마다의 역할. `w:tr` 수와 길이가 같다 (D-42)
    #   full   전폭 행이고 내용이 있다
    #   void   전폭 행이고 비었다
    #   blank  전폭이 아니고 비었다
    #   body   그 밖
    roles: Tuple[str, ...] = ()
    # 정규형 격자의 판별 (D-49). **기존 `kind` 를 바꾸지 않는다** — 나란히
    # 둔 둘째 의견이고, 이관은 T2-2 이후의 일이다
    canon: str = ""                 # 퇴화 | 레코드 후보 | 서식 후보
    cprime: Optional[int] = None    # 본문 행 사이의 변화점
    repeat: Optional[bool] = None   # 같은 서명의 되풀이
    edge: Tuple[int, ...] = ()      # 가장자리로 떼는 행
    full: Tuple[int, ...] = ()      # 전폭 행 (`·` 를 고려한 정의)
    logical: int = 0                # 논리 열 수
    # **풀어도 되는가** (D-91 · "확실할 때만 푼다"). `kind` 는 분석용으로
    # 그대로 두고, 푸는 결정만 여기서 낸다 — 두 뜻을 한 칸에 담으면
    # "퇴화인데 풀지 않는다" 를 적을 자리가 없다
    unwrap: bool = False
    unwrap_why: str = ""            # 풀거나 두는 사유
    # **머리 행의 근거** (D-92). `tblHeader` · 표 스타일 조건부의 머리
    # 서식 · 빈 글자(근거 없음). 1행으로 출력되는 표가 그 행을 머리로
    # 둘지 정하는 데 쓴다 — Emitter 는 이 값만 보고 층을 다시 합성하지
    # 않는다 (D-05)
    head_src: str = ""
    # **DC** — 띠와 본문 구간, 구간마다의 띠 제목 행 (`dla/segments.py`).
    # 자르는 것은 **분석용**이고 출력용이 아니다 (D-48 의 A~D). Emit 과
    # Materialize 는 이 셋을 읽지 않는다
    bands: Tuple[Tuple[int, ...], ...] = ()     # 이어진 전폭 행 묶음
    segs: Tuple[Tuple[int, ...], ...] = ()      # 본문 구간
    titles: Tuple[int, ...] = ()                # 구간마다의 제목 행 (-1 없음)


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


# 이 규칙이 **어느 픽스처를 보고 만들어졌는가.** `captions.TUNED_ON` 과 같은
# 뜻이고, `04_check/labels.py` 가 세 모듈의 것을 한자리에 모아 출력한다 —
# 한 픽스처가 여러 규칙의 근거로 올라오면 그것이 **보여야** 한다.
TUNED_ON = {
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


def _cover(table: ir0.Table):
    """격자 보기 — `(격자 폭, 열 좌표로 덮은 셀을 집는 함수)`.

    폭과 셀이 **정규형 격자**에서 온다. 선언된 셀 수를 폭으로 쓰고 그 번호로
    셀을 집으면 `gridSpan`·`gridBefore`·`gridAfter`·`hMerge` 가 있는 표에서
    **열 좌표와 셀 색인이 어긋난다** (F-44). 좌표계를 잇는 자리는
    `canon.build_cells` 하나다 (D-98).
    """
    mark, origin, width, _note, cells = _canon.build_cells(table)

    def at(row: int, col: int) -> Optional[ir0.Cell]:
        return _canon.cell_at(mark[row], origin[row], cells, col)

    return width, at


def _covered_text(cell: Optional[ir0.Cell]) -> str:
    """덮은 셀의 글자. 행 밖(`·`)이면 빈 글자다."""
    return _text(cell.blocks).strip() if cell is not None else ""


def _covered_picture(cell: Optional[ir0.Cell]) -> bool:
    """덮은 셀에 그림이나 차트가 있는가. 행 밖(`·`)이면 거짓이다."""
    return cell is not None and _has_picture(cell.blocks)


def _is_separator_column(table: ir0.Table, col: int, at) -> bool:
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
        here = _covered_text(at(row, col))
        left = _covered_text(at(row, col - 1))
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

    돌려주는 번호는 **격자 열**이다 — 선언된 셀의 번호가 아니다.
    """
    width, at = _cover(table)
    if width < 3 or header_row(table):
        return None
    for col in range(1, width - 1):
        if not _is_separator_column(table, col, at):
            continue
        if _is_separator_column(table, col - 1, at) \
                or _is_separator_column(table, col + 1, at):
            continue
        return col
    return None


def _all_columns_have_picture(table: ir0.Table) -> bool:
    """**모든 격자 열**에 그림이나 차트가 있는가 (AGENTS §4).

    병합 칸의 그림은 그 칸이 덮은 **열 전부**에 센다 — 병합은 내용이 여러
    열에 걸쳐 있다는 선언이다.
    """
    width, at = _cover(table)
    if not width:
        return False
    for col in range(width):
        if not any(_covered_picture(at(row, col))
                   for row in range(len(table.rows))):
            return False
    return True


def _empty_cell(cell: ir0.Cell) -> bool:
    """글자·그림·중첩 표가 **하나도** 없는 칸."""
    if _text(cell.blocks).strip():
        return False
    if _has_picture(cell.blocks):
        return False
    return not any(isinstance(block, ir0.Table) for block in cell.blocks)


def roles(table: ir0.Table) -> Tuple[str, ...]:
    """행마다의 역할. **구조만 본다** — 글자의 뜻을 읽지 않는다 (D-42).

    전폭 행은 **`canon.is_full` 이 가른다** — `·`(행 밖)가 아닌 칸 전부를
    원점 하나가 덮는 행이다. 좌표계를 잇는 자리는 `canon.build` 한 곳이다.

    전에는 `grid.spans` 의 좌표로 "셀이 하나이고 `0` 에서 격자 끝까지" 를
    **직접 비교**했다. 그 비교는 `gridBefore`·`gridAfter` 로 양 끝이 행 밖인
    행을 전폭에서 떨어뜨리므로, **같은 라벨 안의 `full`(`canon`)과 정의가
    갈려 있었다** (Q-45 · D-97). 두 벌을 한쪽으로 모았다 (D-98).

    **왜 DLA 가 내는가**: 조각 나누기는 "표를 어디서 끊는가" 라는 정책의
    입력이고, 그 판정은 라벨이 할 일이다. Materialize 는 이 라벨로 맥락을
    만들고, Emit 은 그 맥락만 읽는다 (D-05).
    """
    mark, origin, width, _note = _canon.build(table)
    out = []
    for index, row in enumerate(table.rows):
        void = all(_empty_cell(cell) for cell in row.cells)
        if _canon.is_full(mark[index], origin[index], width):
            out.append("void" if void else "full")
        else:
            out.append("blank" if void else "body")
    return tuple(out)


# 음영이 칠하지 않는 값. **글자로 적는다** — `w:fill="auto"` 와
# `w:val="clear"` 는 칠이 없다는 뜻이다 (ECMA-376 `ST_Shd`)
_NO_FILL = ("auto", "")
_NO_SHADE = ("clear", "nil", "")


def _shaded(table: ir0.Table) -> int:
    """칸 음영(`w:shd`)이 **칠하는** 칸 수."""
    got = 0
    for row in table.rows:
        for cell in row.cells:
            prop = cell.props.get("tcPr/shd")
            if prop is None:
                continue
            if (prop.get("fill", "auto") in _NO_FILL
                    and prop.get("val", "clear") in _NO_SHADE):
                continue
            got += 1
    return got


def _header_rows(table: ir0.Table) -> int:
    """`w:tblHeader` 선언이 있는 행 수."""
    return sum(1 for row in table.rows
               if row.props.get("trPr/tblHeader") is not None)


def head_source(table: ir0.Table, sheet) -> str:
    """머리 행의 **근거**. 없으면 빈 글자 (D-92).

    둘을 본다 — 행의 `w:tblHeader` 선언과 표 스타일 조건부의 머리 서식
    (`firstRow`·`firstCol`, `tblLook` 이 켠 것만). 둘 다 없으면 그 표의
    첫 행은 **데이터**이고 머리글이 아니다.

    `tblHeader` 가 **여러 행**에 붙을 수 있으므로 "첫 행에 붙었는가" 를
    따로 본다 — 둘째 행에만 붙은 선언은 첫 행을 머리로 만들지 않는다.
    """
    if table.rows and table.rows[0].props.get("trPr/tblHeader") is not None:
        return "tblHeader"
    got = _borders.analyze(table, sheet)
    return got.head_kind


def unwrap_of(table: ir0.Table, shape, sheet) -> Tuple[bool, str]:
    """**풀어도 되는가** (D-91 · 사용자 결정 2026-12-04).

    표로 남기는 것이 기본이다. 풀어도 **열 이름과 값의 결합을 잃지
    않는다**는 근거가 있을 때만 푼다. 판정은 **정규형 격자**와 **테두리
    층**으로만 하고 고정 수치를 쓰지 않는다.

        (가) 1×1          묶을 열이 없으므로 풀어도 잃는 것이 없다
        (나) 정렬용 표     아래를 **모두** 만족한다
             · 정규형 격자에서 퇴화 (D-52)
             · **보이는 선이 하나도 없다** — 표 스타일과 조건부가 그리는
               선을 포함한다 (D-90 의 층 합성)
             · 칸 음영이 없다
             · `tblHeader` 가 없고 표 스타일이 머리 서식을 켜지 않았다

    가장자리 전폭 행을 꺼내는 것(A-4)은 이 판정과 무관하게 그대로다 —
    전폭 행은 칸이 하나여서 결합을 잃지 않는다.
    """
    rows = len(table.rows)
    width = shape.width
    if rows == 1 and width == 1:
        return True, "(가) 1×1"
    if shape.kind != _canon.DEGENERATE:
        return False, "퇴화가 아니다"
    got = _borders.analyze(table, sheet)
    if got.lines:
        return False, "보이는 선 %d구간" % got.lines
    shade = _shaded(table)
    if shade:
        return False, "칸 음영 %d칸" % shade
    head = _header_rows(table)
    if head:
        return False, "tblHeader %d행" % head
    if got.head_kind:
        return False, "스타일 머리 서식 %s" % got.head_kind
    return True, "(나) 정렬용"


def classify(sites: Tuple[TableSite, ...],
             doc: Optional[ir0.Document] = None
             ) -> Tuple[TableLabel, ...]:
    """표 라벨을 문서 순서로 낸다. 전역 통계를 쓰지 않는다 — 증거가 표 안에 있다.

    `doc` 은 **표 스타일의 테두리**를 읽는 데만 쓴다 (D-90). 문서 단위로
    한 번 합성하고 표마다 조회한다 — `D0` 이 `Stats` 를 그렇게 쓴다.
    """
    sheet = _borders.sheet_of(doc) if doc is not None else {}
    found = []
    for site in sites:
        table = site.table
        rows, cols = dimensions(table)
        if rows == 1:
            kind, source, why = "degenerate_row", "structural", "R_eff=1"
        elif cols == 1 and rows >= 2:
            kind, source, why = "degenerate_col", "structural", "C_eff=1"
        elif _all_columns_have_picture(table):
            kind, source, why = "grid", "inferred", "모든 열에 그림 또는 차트"
        elif separator_column(table) is not None:
            kind, source, why = ("key_value", "inferred",
                                 "구분자 열 c%d" % separator_column(table))
        else:
            kind, source, why = "data", "inferred", "증거 없음"
        shape = _canon.analyze(table)
        can, unwrap_why = unwrap_of(table, shape, sheet)
        head_src = head_source(table, sheet)
        # **DC** — 띠·구간·띠 제목. 분석용 라벨이고 출력은 바꾸지 않는다
        band, segs, titles = _segments.split(table, shape)
        found.append(TableLabel(path=site.path, kind=kind, source=source,
                                evidence=why, rows=rows, cols=cols,
                                roles=roles(table), canon=shape.kind,
                                cprime=shape.cprime, repeat=shape.repeat,
                                edge=shape.edge, full=shape.full,
                                logical=shape.logical,
                                bands=band, segs=segs, titles=titles,
                                unwrap=can, unwrap_why=unwrap_why,
                                head_src=head_src))
    return tuple(found)
