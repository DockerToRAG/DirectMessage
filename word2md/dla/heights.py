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
    → `pStyle`. 전부 침묵하면 `D0` 의 `body_size` 로 내려가고, 그것도
    없으면 `docDefaults` 다. 같은 패키지의 `_run_size` 를 그대로 쓴다 —
    사슬을 복제하면 어긋날 자리가 생긴다.
    """
    found = (_stats._run_size(run, para) if run is not None
             else _stats.para_size(para))
    if found:
        return found
    body = getattr(scale.stat, "body_size", None)
    if body:
        return body
    return scale.default_size or 20


def line_height(para: ir0.Paragraph, sz_half: int) -> int:
    """줄 높이 (twip). `w:spacing/@line` 과 `@lineRule` 을 본다.

        lineRule = exact | atLeast   →  `line` 을 그대로 (twip)
        lineRule = auto · 선언 없음   →  글자 크기 × (line / 240)
    """
    single = int(sz_half / 2 * PT)
    spacing = para.props.get("pPr/spacing")
    line = _attr(spacing, "line")
    rule = _attr(spacing, "lineRule") or "auto"
    if line is None:
        return max(single, 1)
    try:
        value = int(line)
    except ValueError:
        return max(single, 1)
    if rule in ("exact", "atLeast"):
        return max(value, 1)
    return max(int(single * value / LINE_UNIT), 1)


def text_width(para: ir0.Paragraph, scale: Scale) -> float:
    """문단 글자의 폭 합 (twip). **런마다 자기 크기를 쓴다.**"""
    total = 0.0
    for item in para.inlines:
        if not isinstance(item, ir0.Run):
            continue
        single = _size(para, scale, item) / 2 * PT
        for ch in item.text:
            if ch == "\t":
                continue
            total += single * em_ratio(ch, scale.ambiguous)
    return total


def _indent(para: ir0.Paragraph) -> int:
    """`w:ind` 가 깎는 폭. 지시의 `line alignment` 가 이것이다."""
    prop = para.props.get("pPr/ind")
    return max(_int(prop, "left", 0), 0) + max(_int(prop, "right", 0), 0)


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


def para_height(para: ir0.Paragraph, box: Frame, scale: Scale) -> int:
    """문단 높이 = 줄 수 × 줄 높이 + 앞뒤 간격 + 인라인 그림."""
    usable = max(box.width - _indent(para), 1)
    lines = max(1, math.ceil(text_width(para, scale) / usable))
    spacing = para.props.get("pPr/spacing")
    gap = max(_int(spacing, "before", 0), 0) + max(_int(spacing, "after", 0),
                                                   0)
    return lines * line_height(para, _size(para, scale)) + gap \
        + picture_height(para)


def table_height(table: ir0.Table, box: Frame, scale: Scale) -> int:
    """표 높이. `trHeight` 가 있으면 그 값, 없으면 셀로 추정한다.

    셀 폭은 `w:tblGrid/w:gridCol` 이 **절대값으로** 선언한다. 없으면 단
    폭을 셀 수로 나눈다.
    """
    total = 0
    grid = [length.value for length in table.grid]
    for row in table.rows:
        told = max(_int(row.props.get("trPr/trHeight"), "val", 0), 0)
        if told:
            total += told
            continue
        tallest = 0
        at = 0
        for cell in row.cells:
            span = max(cell.grid_span, 1)
            if grid:
                wide = sum(grid[at:at + span]) or box.width
            else:
                wide = max(box.width // max(len(row.cells), 1), 1)
            at += span
            inner = dataclasses.replace(box, width=max(wide, 1))
            tallest = max(tallest, block_height(cell.blocks, inner, scale))
        total += tallest
    return total


def block_height(blocks, box: Frame, scale: Scale) -> int:
    total = 0
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            total += para_height(block, box, scale)
        elif isinstance(block, ir0.Table):
            total += table_height(block, box, scale)
        elif isinstance(block, ir0.Sdt):
            total += block_height(block.blocks, box, scale)
    return total


def heights(doc: ir0.Document, scale: Scale) -> List[int]:
    """최상위 block 마다의 높이 (twip). 문서 순서다."""
    box = frames(doc)
    out = []
    for index, block in enumerate(doc.body):
        here = box.get(index, Frame(height=1, width=1))
        out.append(block_height([block], here, scale))
    return out


def line_scale(doc: ir0.Document, scale: Scale) -> int:
    """척도 `s` — **그 문서의 줄 높이 중위값**. 상수가 아니다."""
    found = []
    for block in doc.body:
        for para in _every(block):
            if para.text.strip():
                found.append(line_height(para, _size(para, scale)))
    if not found:
        return max(int(20 / 2 * PT), 1)
    found.sort()
    return max(found[len(found) // 2], 1)


def _every(block):
    if isinstance(block, ir0.Paragraph):
        yield block
    elif isinstance(block, ir0.Table):
        for row in block.rows:
            for cell in row.cells:
                for inner in cell.blocks:
                    yield from _every(inner)
    elif isinstance(block, ir0.Sdt):
        for inner in block.blocks:
            yield from _every(inner)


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
