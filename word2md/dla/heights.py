# -*- coding: utf-8 -*-
"""높이 추정기 — `P₁` 의 재료 (`05_external/PAGE_CRITERION.md` §2·§4).

## 무엇을 추정하나

블록의 **높이**를 twip 으로 센다. 누적 높이가 쪽 높이의 배수에 가까운
자리가 쪽 경계일 확률이 높다.

    쪽 높이 H = pgSz.h − pgMar.top − pgMar.bottom
    단   폭 W = (pgSz.w − left − right − gutter×(columns−1)) / columns

**머리말·꼬리말은 쪽 계산에서 제외한다**(지시) — `pgMar/@header`·`@footer`
를 쓰지 않는다. 그래서 `w:titlePg`(55 문서)가 `H` 를 바꾸지 않는다.

## 상수는 하나다 — 글자 폭

`w:sz` 는 글자 **높이**이고 폭은 글꼴 메트릭에 있다. 글꼴은 임베드돼 있지
않고 렌더러는 쓸 수 없으므로, **문서에서 유도할 수 없는 유일한 값**이다.
유니코드 표준 부속서 **UAX #11 East Asian Width** 를 쓴다 (D-32).

    EAW ∈ {W, F}  → 1.0 em      그 밖 → 0.5 em

쟁점은 `A`(Ambiguous)다 — 코퍼스 글자의 **20.3%** 이고 키릴·그리스·
`–`·`※`·`°` 가 전부 여기 든다. `0.5` 로 두고 민감도로 검증한다.

## 척도도 문서에서 나온다

경계 확률의 척도 `s` 는 **그 문서의 줄 높이 중위값**이다. 임계값
`τ = H_b(p̄)` 도 문서마다 다시 계산한다. 절대값 상수가 아니다.
"""

from __future__ import annotations

import dataclasses
import math
import unicodedata
from typing import Dict, List, Optional, Tuple

from .. import grid as _grid
from .. import ir0
from . import stats as _stats

# twip 환산. 단위 환산이고 튜닝한 값이 아니다
PT = 20                     # 1 pt = 20 twip
EMU = 635                   # 1 twip = 635 EMU
LINE_UNIT = 240             # `lineRule=auto` 의 한 줄 = 240

# UAX #11 등급 → em 비율 (D-32)
WIDE = ("W", "F")


def em_ratio(ch: str, ambiguous: float = 0.5) -> float:
    """글자 하나의 em 비율. `ambiguous` 는 민감도 점검용으로만 흔든다."""
    grade = unicodedata.east_asian_width(ch)
    if grade in WIDE:
        return 1.0
    if grade == "A":
        return ambiguous
    return 0.5


@dataclasses.dataclass(frozen=True)
class Frame:
    """한 절의 쪽 기하.

    `usable` 이 거짓이면 **추정하지 않는다.** `pgSz` 가 없거나 0 인 문서가
    실측 18 개(절 없음 7 · `pgSz` 0 인 11)인데, 그대로 추정하면 `H` 가 1
    twip 이 되어 **블록마다 경계가 생긴다** — 실측으로 `task_list.docx` 의
    목록 7 항목이 7 쪽이 됐다.
    """

    height: int = 0           # H
    width: int = 0            # 단 폭
    columns: int = 1
    usable: bool = False


def _attr(prop: Optional[ir0.Prop], name: str) -> Optional[str]:
    if prop is None:
        return None
    for key, value in prop.attrs:
        if key == name:
            return value
    return None


def _int(prop: Optional[ir0.Prop], name: str, fallback: int = 0) -> int:
    got = _attr(prop, name)
    try:
        return int(got) if got is not None else fallback
    except ValueError:
        return fallback


def _margin(section: ir0.Section, name: str) -> int:
    """`pgMar/@name`. `margins` 는 `{이름: Prop}` 이고 속성 키가 그 이름이다."""
    prop = section.margins.get(name)
    return _int(prop, name, 0)


def frame(section: ir0.Section) -> Frame:
    """절 하나의 기하. 다단이면 **단 폭**을 돌려준다 (D-34)."""
    page_w, page_h = section.page
    height = page_h.value - _margin(section, "top") - _margin(section,
                                                              "bottom")
    body = page_w.value - _margin(section, "left") - _margin(section, "right")
    columns = max(section.columns, 1)
    width = (body - section.gutter * (columns - 1)) // columns
    return Frame(height=max(height, 1), width=max(width, 1), columns=columns,
                 usable=page_h.value > 0 and height > 0 and width > 0)


def frames(doc: ir0.Document) -> Dict[int, Frame]:
    """block 번호 → 그 block 이 속한 절의 기하.

    절은 `Section.at` 에서 **끝난다.** 본문 끝 절(`at == -1`)이 그 뒤
    전부를 맡는다.
    """
    out: Dict[int, Frame] = {}
    ordered = [s for s in doc.sections if s.at >= 0]
    tail = next((s for s in doc.sections if s.at < 0), None)
    for index in range(len(doc.body)):
        found = next((s for s in ordered if index <= s.at), None)
        if found is None:
            found = tail
        if found is not None:
            out[index] = frame(found)
    return out


# ── 문단 ────────────────────────────────────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Scale:
    """문서에서 유도한 기준값 묶음.

    `stat` 은 `D0` 의 `Stats` 다 — `body_size` 를 **글자 크기의 폴백**으로
    쓴다. 그것이 `D0 ≺ P₁` 의 실제 이유다. `ambiguous` 는 민감도 점검용으로
    만 흔든다 (D-32).
    """

    stat: object = None
    default_size: Optional[int] = None
    ambiguous: float = 0.5


def _size(para: ir0.Paragraph, scale: Scale,
          run: Optional[ir0.Run] = None) -> int:
    """실효 글자 크기 (half-point).

    선언 사슬은 `stats` 가 이미 통일해 뒀다 (D-31) — 런 직접 → `rStyle`
    → `pStyle`. 전부 침묵하면 문단 서식 층의 크기(`StyleRef.format.size` —
    pStyle 이 없는 문단에서는 **기본 문단 스타일**의 것 · F-151 · D-168)로,
    그것도 없으면 `D0` 의 `body_size` 로 내려가고, 그것도 없으면
    `docDefaults` 다. 문단 스타일 사슬이 문서 기본값보다 앞이다 (D-157).
    같은 패키지의 `_run_size` 를 그대로 쓴다 — 사슬을 복제하면 어긋날 자리가
    생긴다.
    """
    found = (_stats._run_size(run, para) if run is not None
             else _stats.para_size(para))
    if found:
        return found
    if para.style.format.size:
        return para.style.format.size
    body = getattr(scale.stat, "body_size", None)
    if body:
        return body
    return scale.default_size or 20


# ── 문단 서식 선언의 층 (D-157 · F-97) ──────────────────────────────────
#
# 줄 간격 · 앞뒤 간격 · 들여쓰기는 여러 층에서 오고 **속성마다** 가까운 층이
# 이긴다 — `w:spacing` 의 `before` 와 `line` 이 다른 층에서 올 수 있다.
#
#     줄 간격 · 앞뒤 간격   문단 직접 > 문단 스타일 사슬 > 표 스타일 사슬
#                          > 문서 기본값
#     들여쓰기             문단 직접 > 번호 수준 > 문단 스타일 사슬
#                          > 표 스타일 사슬 > 문서 기본값
#
# 표 안 문단에 걸린 스타일이 **기본 문단 스타일**이면 표 스타일 사슬이 문단
# 스타일보다 앞이다 — Word 가 표 글자에서 보이는 순서다(Q-124 의 W). 줄 간격은
# `line` 과 **그 층의** `lineRule` 을 한 짝으로 고른다. 정수로 읽히지 않는 값은
# 그 층이 침묵한 것으로 본다. 문단 스타일 사슬은 reader 가 합성해 두었고
# (`StyleRef.format`) 표 스타일 사슬은 여기서 걷는다 — `borders.sheet_of` 와
# 같이 reader 는 표 스타일의 선언만 담았다 (D-90).

# 표 스타일 사슬의 순환 방어. `styles._MAX_CHAIN` 과 같은 뜻이다
_MAX_CHAIN = 16


@dataclasses.dataclass(frozen=True)
class Decl:
    """문서 단위 선언 묶음 (D-157). `heights` · `line_scale` 가 문서에서 만든다."""

    defaults: ir0.ParaFormat = ir0.ParaFormat()
    # `styleId` → 표 스타일. 같은 id 가 둘이면 뒤의 것이다(`borders.sheet_of`)
    tables: Dict[str, ir0.TableStyle] = dataclasses.field(
        default_factory=dict)
    default_table: str = ""
    # `(numId, ilvl)` → 번호 수준의 들여쓰기
    levels: Dict[Tuple[str, int], ir0.ParaFormat] = dataclasses.field(
        default_factory=dict)


def declarations(doc: ir0.Document) -> Decl:
    """문서의 선언 묶음 — 문서 기본값 · 표 스타일 · 번호 수준."""
    return Decl(
        defaults=doc.para_defaults,
        tables={one.ident: one for one in doc.table_styles},
        default_table=next((one.ident for one in doc.table_styles
                            if one.default), ""),
        levels={(num.num_id, level.ilvl): level.ind
                for num in doc.numbering_defs for level in num.levels})


def _number(prop: Optional[ir0.Prop], *names: str) -> Optional[int]:
    """이름 가운데 **정수로 읽히는** 첫 값. 없으면 `None` — 그 층은 침묵한다.

    둘째 이름부터는 판마다 다른 같은 뜻의 이름이다(`left` · `start`).
    """
    for name in names:
        got = _attr(prop, name)
        if got is None:
            continue
        try:
            return int(got)
        except ValueError:
            continue
    return None


def _layer(props) -> ir0.ParaFormat:
    """`pPr/spacing` · `pPr/ind` 를 가진 속성 묶음 하나 → 한 층.

    문단 직접(`Paragraph.props`)과 표 스타일(`TableStyle.props`)이 이 꼴이다.
    """
    spacing = props.get("pPr/spacing")
    ind = props.get("pPr/ind")
    line = _number(spacing, "line")
    return ir0.ParaFormat(
        before=_number(spacing, "before"), after=_number(spacing, "after"),
        line=line,
        line_rule=(_attr(spacing, "lineRule") or "") if line is not None
        else "",
        left=_number(ind, "left", "start"), right=_number(ind, "right",
                                                          "end"))


def _table_chain(table: Optional[ir0.Table], decl: Decl):
    """표 스타일 사슬 — 가까운 것부터. 표에 스타일이 없거나 문서에 없는
    스타일을 가리키면 **기본 표 스타일**의 사슬이다."""
    if table is None:
        return []
    ident = table.style.ident
    if ident not in decl.tables:
        ident = decl.default_table
    out = []
    seen = set()
    while (ident and ident in decl.tables and ident not in seen
           and len(out) < _MAX_CHAIN):
        seen.add(ident)
        out.append(decl.tables[ident])
        ident = decl.tables[ident].based
    return out


def _numbered(para: ir0.Paragraph, decl: Decl) -> Optional[ir0.ParaFormat]:
    """번호 수준의 들여쓰기 층. 문단 직접 `numPr` 가 이기고 없으면 스타일
    사슬의 번호다. `numId` 0 은 번호를 끈 것이다."""
    ref = para.numbering
    if ref is not None and ref.num_id:
        key = (ref.num_id, ref.level)
    elif para.style.num_id:
        key = (para.style.num_id, para.style.num_ilvl or 0)
    else:
        return None
    if key[0] == "0":
        return None
    return decl.levels.get(key)


def _first(layers, name: str) -> Optional[int]:
    return next((getattr(one, name) for one in layers
                 if getattr(one, name) is not None), None)


def effective(para: ir0.Paragraph, table: Optional[ir0.Table],
              decl: Decl) -> ir0.ParaFormat:
    """문단 하나의 **실효** 간격 · 줄 간격 · 들여쓰기 — 머리말의 층 순서.

    `table` 은 문단을 담은 **가장 안쪽** 표다(표 밖이면 `None`).
    """
    style = [para.style.format]
    tables = [_layer(one.props) for one in _table_chain(table, decl)]
    middle = (tables + style if table is not None and para.style.default
              else style + tables)
    spaced = [_layer(para.props)] + middle + [decl.defaults]
    number = _numbered(para, decl)
    indented = spaced[:1] + ([number] if number is not None else []) \
        + spaced[1:]
    line = next((one for one in spaced if one.line is not None), None)
    return ir0.ParaFormat(
        before=_first(spaced, "before"), after=_first(spaced, "after"),
        line=line.line if line is not None else None,
        line_rule=line.line_rule if line is not None else "",
        left=_first(indented, "left"), right=_first(indented, "right"))


def line_height(form: ir0.ParaFormat, sz_half: int) -> int:
    """줄 높이 (twip). 실효 `line` 과 `lineRule` 을 본다.

        lineRule = exact             →  `line` 을 그대로 (twip)
        lineRule = atLeast           →  `line` 과 글자 크기의 한 줄 가운데 큰 것
        lineRule = auto · 선언 없음   →  글자 크기 × (line / 240)

    `atLeast` 는 **최소값**이다 (F-109 · D-157) — 전에는 `exact` 와 같이 읽어
    `line="0"` 이면 줄 높이가 1 twip 이었다.
    """
    single = int(sz_half / 2 * PT)
    if form.line is None:
        return max(single, 1)
    if form.line_rule == "atLeast":
        return max(form.line, single, 1)
    if form.line_rule == "exact":
        return max(form.line, 1)
    return max(int(single * form.line / LINE_UNIT), 1)


def _runs(inlines):
    """글자를 가진 런 — `ir0.text_of` 와 **같은 길**이다 (F-96 · D-157).

    하이퍼링크는 직속 런을, 인라인 `Sdt` 는 감싼 문단의 인라인을 다시 본다.
    전에는 문단 직속 런만 보아 그 안의 글자가 줄 폭에서 빠졌다.
    """
    for item in inlines:
        if isinstance(item, ir0.Run):
            yield item
        elif isinstance(item, ir0.Hyperlink):
            for inner in item.children:
                if isinstance(inner, ir0.Run):
                    yield inner
        elif isinstance(item, ir0.Sdt):
            for block in item.blocks:
                if isinstance(block, ir0.Paragraph):
                    yield from _runs(block.inlines)


def _glyphs(para: ir0.Paragraph, scale: Scale):
    """문단 글자마다의 폭 (twip) — 런마다 자기 크기 × `em_ratio`. 탭은 뺀다.

    `text_width` 와 `widest_glyph` 가 이 한 길로 글자 폭을 읽는다.
    """
    for item in _runs(para.inlines):
        single = _size(para, scale, item) / 2 * PT
        for ch in item.text:
            if ch == "\t":
                continue
            yield single * em_ratio(ch, scale.ambiguous)


def text_width(para: ir0.Paragraph, scale: Scale) -> float:
    """문단 글자의 폭 합 (twip). **런마다 자기 크기를 쓴다.**"""
    total = 0.0
    for width in _glyphs(para, scale):
        total += width
    return total


def widest_glyph(para: ir0.Paragraph, scale: Scale) -> float:
    """문단에서 가장 넓은 글자의 폭 (twip). 글자가 없으면 0 이다."""
    return max(_glyphs(para, scale), default=0.0)


def _indent(form: ir0.ParaFormat) -> int:
    """실효 `w:ind` 가 깎는 폭. 지시의 `line alignment` 가 이것이다."""
    return max(form.left or 0, 0) + max(form.right or 0, 0)


def picture_height(para: ir0.Paragraph) -> int:
    """인라인 그림·차트의 높이 합 (twip). **떠 있는 것은 0** 이다."""
    total = 0
    for item in para.inlines:
        if not isinstance(item, (ir0.Drawing, ir0.Chart)):
            continue
        if item.anchored:
            continue            # 본문 흐름을 밀지 않는다
        total += item.height.value // EMU
    return total


def para_height(para: ir0.Paragraph, box: Frame, scale: Scale, decl: Decl,
                table: Optional[ir0.Table] = None) -> int:
    """문단 높이 = 줄 수 × 줄 높이 + 앞뒤 간격 + 인라인 그림.

    간격 · 줄 간격 · 들여쓰기는 **실효** 선언이다 (`effective` · D-157).

    쓸 폭의 바닥은 **그 문단에서 가장 넓은 글자의 폭**이다 (F-159) — 줄은
    글자 사이에서만 나뉘므로 한 줄에는 글자가 하나 이상 놓인다. 들여쓰기가
    칸이나 단의 폭 이상이면 전에는 쓸 폭이 1 twip 으로 눌려 글자 폭
    (twip)만큼 줄을 셌다. 바닥은 쓸 폭이 그 글자보다 좁을 때만 걸린다. Word
    가 이 자리(한 줄에 한 자로 놓는지 · 들여쓰기를 줄이는지)를 실제로 어떻게
    놓는지는 재지 않았다 — 바닥은 최소 가정이다.
    """
    form = effective(para, table, decl)
    usable = max(box.width - _indent(form), widest_glyph(para, scale), 1)
    lines = max(1, math.ceil(text_width(para, scale) / usable))
    gap = max(form.before or 0, 0) + max(form.after or 0, 0)
    return lines * line_height(form, _size(para, scale)) + gap \
        + picture_height(para)


# 칸 여백의 쪽 이름. 좌우는 판마다 다른 이름(`start` · `end`)을 함께 읽는다
_MARGIN_NAMES = (("top", ("top",)), ("bottom", ("bottom",)),
                 ("left", ("left", "start")), ("right", ("right", "end")))


def _margins(prop: Optional[ir0.Prop]) -> Dict[str, int]:
    """`w:tblCellMar` · `w:tcMar` 하나 → 선언한 쪽만 `{쪽: twip}`.

    `w:type` 이 `dxa`(또는 없음)이면 `w:w` 이고 그 밖(`nil` · `pct` · `auto`)은
    0 이다 — 선언은 했으므로 그 쪽은 이 층에서 끝난다.
    """
    out: Dict[str, int] = {}
    if prop is None:
        return out
    for side, names in _MARGIN_NAMES:
        for name in names:
            child = prop.child(name)
            if child is None:
                continue
            value = 0
            if (child.get("type") or "dxa") == "dxa":
                value = max(_number(child, "w") or 0, 0)
            out[side] = value
            break
    return out


def cell_margins(table: ir0.Table, cell: ir0.Cell, decl: Decl) -> Dict[str,
                                                                    int]:
    """칸 여백 (twip) — 칸 `tcMar` > 표 `tblCellMar` > 표 스타일 사슬.

    쪽마다 따로 물려받는다. 아무 층도 말하지 않은 쪽은 0 이다 (D-157 · ㉣-2).
    """
    layers = ([_margins(cell.props.get("tcPr/tcMar")),
               _margins(table.props.get("tblPr/tblCellMar"))]
              + [_margins(one.props.get("tblPr/tblCellMar"))
                 for one in _table_chain(table, decl)])
    return {side: next((one[side] for one in layers if side in one), 0)
            for side, _ in _MARGIN_NAMES}


def table_height(table: ir0.Table, box: Frame, scale: Scale,
                 decl: Decl) -> int:
    """표 높이 — 행 높이(`row_heights`)의 합."""
    return sum(row_heights(table, box, scale, decl))


def row_heights(table: ir0.Table, box: Frame, scale: Scale,
                decl: Decl) -> List[int]:
    """행마다의 높이. 행마다 `trHeight` 와 칸 내용 가운데 큰 것이다.

    합이 표 높이다(`table_height`). 행 하나씩 따로 부르지 않는다 — 세로
    병합은 덮는 행들을 함께 보아야 하므로 표 전체에서 센다. `P₁` 의 틈 추정이
    캐시가 든 표를 행으로 가를 때 이 열을 쓴다 (D-173).

    `hRule="exact"` 면 선언값 그대로다 — 그 밖(`atLeast` · 선언 없음)은
    **최소값**이라 내용이 더 크면 내용이다 (D-157 · ㉣-1). 칸 내용은 칸
    여백을 깎은 폭으로 줄을 세고 위아래 여백을 더한다(㉣-2).

    셀 폭은 `w:tblGrid/w:gridCol` 이 **절대값으로** 선언한다 — 칸이 덮는
    격자 열의 폭을 더한다. 칸의 격자 자리는 `grid.spans` 가 잰다 — 행이
    `gridBefore` 로 앞쪽 격자 칸을 비우면 첫 칸은 그 뒤 열에서 시작한다
    (D-51 · F-50). 격자 선언이 없으면 단 폭을 셀 수로 나눈다.

    ## 세로 병합 (F-161)

    `w:vMerge` 로 병합을 여는 칸(`restart`)과 그 아래 같은 격자 자리에서
    잇는 칸(`continue`)은 여러 행에 걸친 **한 칸**이다 (ECMA-376 §17.4.85 —
    `restart` 가 병합 묶음을 열고 `continue` 가 잇는다). 그래서 여는 칸의
    내용 높이(칸 여백 포함)를 그 행 하나에 싣지 않는다 — 병합된 칸은 덮는
    행들의 자리를 함께 쓴다. 덮는 행 높이의 합이 그 내용 높이보다 작으면
    모자란 만큼을 병합의 **마지막 행**에 더한다. 그 행이 `hRule="exact"` 면
    더하지 않는다 — 넘치는 내용은 잘린다. 병합 안의 `continue` 칸은 따로
    세지 않는다. 앞에 연 병합이 없는 `continue` 칸은 보통 칸으로 센다. 병합이
    여럿이면 마지막 행이 위인 것부터 더한다 — 뒤 병합은 앞 병합이 늘린 행을
    본다. 전에는 여는 칸의 내용이 그 행의 높이가 되고 덮는 행들이 제 칸
    높이를 또 더해 높이를 부풀렸다.

    근거는 그 선언의 뜻과 Word 화면(병합된 칸은 덮는 행들에 걸친 한 칸으로
    보인다)뿐이고 **Word 로 재지 않았다** — 내용이 덮는 행들보다 클 때 어느
    행이 늘어나는지(여기서는 마지막 행)와 행 높이가 어떻게 나뉘는지 모른다.
    Q-177 의 바로잡기 (ㄴ) 과 같은 규칙이다.
    """
    grid = [length.value for length in table.grid]
    rows: List[int] = []
    exact: List[bool] = []
    groups = []               # (덮는 마지막 행, 연 행, 격자 시작, 내용 높이)
    opened = {}               # 격자 시작 → (연 행, 내용 높이, 덮는 마지막 행)
    for index, (row, places) in enumerate(zip(table.rows,
                                              _grid.spans(table))):
        prop = row.props.get("trPr/trHeight")
        told = max(_int(prop, "val", 0), 0)
        fixed = bool(told) and _attr(prop, "hRule") == "exact"
        tallest = 0
        kept = set()
        for start, end, cell in places:
            if cell.v_merge == "continue" and start in opened:
                first, high, _ = opened[start]
                opened[start] = (first, high, index)
                kept.add(start)
                continue
            if fixed and cell.v_merge != "restart":
                continue
            if grid:
                wide = sum(grid[start:end]) or box.width
            else:
                wide = max(box.width // max(len(row.cells), 1), 1)
            mar = cell_margins(table, cell, decl)
            inner = dataclasses.replace(
                box, width=max(wide - mar["left"] - mar["right"], 1))
            high = (block_height(cell.blocks, inner, scale, decl, table)
                    + mar["top"] + mar["bottom"])
            if cell.v_merge == "restart":
                if start in opened:
                    first, was, last = opened.pop(start)
                    groups.append((last, first, start, was))
                opened[start] = (index, high, index)
                kept.add(start)
                continue
            tallest = max(tallest, high)
        for start in sorted(opened):
            if start not in kept:
                first, high, last = opened.pop(start)
                groups.append((last, first, start, high))
        rows.append(told if fixed else max(told, tallest))
        exact.append(fixed)
    groups.extend((last, first, start, high)
                  for start, (first, high, last) in sorted(opened.items()))
    for last, first, _, high in sorted(groups):
        short = high - sum(rows[first:last + 1])
        if short > 0 and not exact[last]:
            rows[last] += short
    return rows


def block_height(blocks, box: Frame, scale: Scale, decl: Decl,
                 table: Optional[ir0.Table] = None) -> int:
    """블록 열의 높이 합. `table` 은 그 블록들을 담은 가장 안쪽 표다."""
    total = 0
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            total += para_height(block, box, scale, decl, table)
        elif isinstance(block, ir0.Table):
            total += table_height(block, box, scale, decl)
        elif isinstance(block, ir0.Sdt):
            total += block_height(block.blocks, box, scale, decl, table)
    return total


def heights(doc: ir0.Document, scale: Scale) -> List[int]:
    """최상위 block 마다 **쪽에서 차지하는** 높이 (twip). 문서 순서다.

    다단 절의 블록은 단 폭으로 줄을 센 높이를 **단 수로 나눈다**(올림) — 한
    쪽에 단 수만큼 들어간다 (F-108 · D-157). 전에는 그 높이를 한 단짜리 쪽에
    쌓아 단이 둘이면 쪽을 두 배로 썼다.
    """
    box = frames(doc)
    decl = declarations(doc)
    out = []
    for index, block in enumerate(doc.body):
        here = box.get(index, Frame(height=1, width=1))
        tall = block_height([block], here, scale, decl)
        out.append(-(-tall // here.columns))
    return out


def line_scale(doc: ir0.Document, scale: Scale) -> int:
    """척도 `s` — **그 문서의 줄 높이 중위값**. 상수가 아니다."""
    decl = declarations(doc)
    found = []
    for block in doc.body:
        for para, table in _every(block):
            if para.text.strip():
                found.append(line_height(effective(para, table, decl),
                                         _size(para, scale)))
    if not found:
        return max(int(20 / 2 * PT), 1)
    found.sort()
    return max(found[len(found) // 2], 1)


def _every(block, table: Optional[ir0.Table] = None):
    """`(문단, 그 문단을 담은 가장 안쪽 표)` — 표 칸과 블록 `Sdt` 안까지."""
    if isinstance(block, ir0.Paragraph):
        yield block, table
    elif isinstance(block, ir0.Table):
        for row in block.rows:
            for cell in row.cells:
                for inner in cell.blocks:
                    yield from _every(inner, block)
    elif isinstance(block, ir0.Sdt):
        for inner in block.blocks:
            yield from _every(inner, table)


# ── 경계 확률과 판정 (기준 문서 §4·§5) ──────────────────────────────────


def probability(cumulative: int, page: int, scale: int) -> float:
    """$p_j = e^{-d_j}(1 - e^{-H/s})$. 보정 인자도 문서에서 나온다.

    `d_j = min(r, H−r) / s` 이고 `r = cumulative mod H` 다. 경계에 닿으면
    `d=0`, 한 줄 어긋나면 `d=1` 이다.

    `(1 - e^{-H/s})` 를 곱하는 이유: `p=1` 이면 `log(1-p)` 가 발산한다.
    열린 구간으로 밀어야 CE 가 유한하다.
    """
    rest = cumulative % page
    span = min(rest, page - rest) / max(scale, 1)
    return math.exp(-span) * (1.0 - math.exp(-page / max(scale, 1)))


def cross_entropy(probs, truth) -> float:
    """$-\\frac1N \\sum [y\\log p + (1-y)\\log(1-p)]$."""
    total = 0.0
    count = 0
    for prob, yes in zip(probs, truth):
        prob = min(max(prob, 1e-12), 1.0 - 1e-12)
        total -= math.log(prob) if yes else math.log(1.0 - prob)
        count += 1
    return total / count if count else 0.0


def binary_entropy(rate: float) -> float:
    """$H_b(\\bar p)$ — **상수 예측기의 CE**. 문서마다 다시 계산한다."""
    if rate <= 0.0 or rate >= 1.0:
        return 0.0
    return -(rate * math.log(rate) + (1.0 - rate) * math.log(1.0 - rate))
