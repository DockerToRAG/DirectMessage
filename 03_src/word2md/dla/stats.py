# -*- coding: utf-8 -*-
"""문서 전역 통계. **한 번 계산해서 모든 DLA 패스가 공유한다.**

## 왜 한곳에 모으는가

옛 구현에서는 패스마다 문서를 다시 훑었다 — 실측 `headings.py` 7회 ·
`layout.py` 7회. 같은 양을 서로 다르게 재던 자리이고, 패스 18 의 관문이
"문서 전체에 수준 선언 0개" 를 잘못 계산해 실패한 원인이다.

## 임계값을 두지 않는다. 순위만 쓴다

`20pt 이상이면 제목` 은 임계값이고, 임계값 스윕으로 분리 불가능한 쌍을
만들 수 있다. `이 문서에서 두 번째로 큰 크기` 는 순위이고, 문서마다 스스로
재조정되므로 같은 공격이 통하지 않는다. 그래서 이 모듈이 내는 것은 전부
**그 문서 안에서의 서열**이다.

본문 기준값(`body_size`·`median_len`)도 문서에서 유도한다. 상수가 없다.
"""

from __future__ import annotations

import dataclasses
from typing import Optional, Tuple

from .. import ir0
from .walk import Site


def _int(text: str) -> Optional[int]:
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def _run_size(run: ir0.Run,
              para: Optional[ir0.Paragraph] = None) -> Optional[int]:
    """런의 **실효** 글자 크기 (half-point). 가까운 선언이 이긴다.

        런 직접 `rPr/sz`  →  런의 `rStyle`  →  문단의 `pStyle`

    맨 끝은 `styles.py` 가 `docDefaults` 까지 내려 채운 값이다. 추측이 아니라
    전부 선언이고, 어느 것도 없으면 `None` 을 준다 — 없는 값을 지어내면 그
    추측이 증거로 둔갑한다.
    """
    prop = run.props.get("rPr/sz")
    if prop is not None:
        found = _int(prop.val)
        if found is not None:
            return found
    if run.style.size is not None:
        return run.style.size
    if para is not None:
        return para.style.size
    return None


def para_size(para: ir0.Paragraph) -> Optional[int]:
    """문단의 실효 글자 크기. 런이 여럿이면 최대."""
    found = [s for s in (_run_size(r, para) for r in para.inlines
                         if isinstance(r, ir0.Run)) if s is not None]
    return max(found) if found else para.style.size


def para_bold(para: ir0.Paragraph) -> bool:
    """글자가 있는 런이 **전부** 굵으면 참. 부분 강조는 제목 단서가 아니다.

    런이 침묵하면 런의 `rStyle`, 그다음 문단의 `pStyle` 로 내려간다. 가까운
    선언이 이긴다.
    """
    runs = [r for r in para.inlines
            if isinstance(r, ir0.Run) and r.text.strip()]
    if not runs:
        return False
    for run in runs:
        prop = run.props.get("rPr/b")
        if prop is not None:
            if prop.val in ("0", "false"):
                return False
            continue
        got = run.style.bold
        if got is None:
            got = para.style.bold
        if not got:
            return False
    return True


def space_before(para: ir0.Paragraph) -> Optional[int]:
    """문단 앞 간격. 직접 선언이 없으면 스타일이 합성한 값을 쓴다."""
    prop = para.props.get("pPr/spacing")
    if prop is not None:
        found = _int(prop.get("before"))
        if found is not None:
            return found
    return para.style.space_before


@dataclasses.dataclass(frozen=True)
class Stats:
    """한 문서에서 유도한 기준값과 서열."""

    body_size: Optional[int] = None
    median_len: int = 0
    # 본문보다 큰 크기를 큰 것부터 0, 1, 2 …
    size_tiers: Tuple[Tuple[int, int], ...] = ()
    # 문단 앞 간격을 큰 것부터 0, 1, 2 …
    space_tiers: Tuple[Tuple[int, int], ...] = ()

    def size_tier(self, size: Optional[int]) -> Optional[int]:
        if size is None:
            return None
        for value, tier in self.size_tiers:
            if value == size:
                return tier
        return None

    def space_tier(self, before: Optional[int]) -> Optional[int]:
        if before is None:
            return None
        for value, tier in self.space_tiers:
            if value == before:
                return tier
        return None


def _rank(values) -> Tuple[Tuple[int, int], ...]:
    """큰 값부터 0, 1, 2 … 를 매긴다. 같은 값은 같은 서열."""
    return tuple((value, tier)
                 for tier, value in enumerate(sorted(set(values), reverse=True)))


def measure(sites: Tuple[Site, ...],
            default_size: Optional[int] = None) -> Stats:
    """본문 문단만으로 기준값을 세운다. 표 셀 안은 제외한다.

    `default_size` 는 `Document.default_size`(`w:docDefaults`)이고 **마지막
    수단**이다. 실측 근거: 이 값 없이는 `L1_spec02` 의 `body_size` 가 캡션
    크기 18 로 잡힌다 — 본문 문단이 아무 선언도 않아서 가중치에 안 들어가고,
    선언이 있는 제목·캡션만 집계되기 때문이다.
    """
    body = [s for s in sites if not s.in_table]

    # 본문 글자 크기 = 글자 수로 가중한 최빈값. 동점이면 작은 크기가 이긴다
    weight = {}
    for site in body:
        runs = [r for r in site.para.inlines if isinstance(r, ir0.Run)]
        for run in runs:
            size = _run_size(run, site.para)
            if size is None:
                size = default_size          # 마지막 수단
            if size is not None:
                weight[size] = weight.get(size, 0) + len(run.text)
        if not runs and site.para.style.size is not None:
            # 런이 없는 문단. 글자가 0 이라 본문 크기 경쟁에는 끼우지 않되
            # (가중 0) 크기 자체는 등록한다
            weight.setdefault(site.para.style.size, 0)
    body_size = None
    if weight:
        body_size = sorted(weight.items(), key=lambda kv: (-kv[1], kv[0]))[0][0]

    # 본문 문단 길이의 중위값. 목록과 빈 문단은 빼고 센다
    lengths = sorted(len(s.text.strip()) for s in body
                     if s.text.strip() and s.para.numbering is None)
    median_len = lengths[len(lengths) // 2] if lengths else 0

    sizes = [] if body_size is None else [
        size for size in weight if size > body_size]
    befores = [b for b in (space_before(s.para) for s in body)
               if b is not None and b > 0]
    return Stats(body_size=body_size, median_len=median_len,
                 size_tiers=_rank(sizes), space_tiers=_rank(befores))


def _shaded(cell) -> bool:
    shd = cell.props.get("tcPr/shd")
    if shd is None:
        return False
    return not (shd.get("fill", "auto") in ("auto", "")
                and shd.val in ("clear", "nil", ""))


def _bold_cell(cell) -> bool:
    paras = [b for b in cell.blocks
             if isinstance(b, ir0.Paragraph) and b.text.strip()]
    return bool(paras) and all(para_bold(p) for p in paras)


def heady_row(row) -> bool:
    """행 하나가 **머리꼴**인가. `w:tblHeader` 선언 또는 서식이다.

        (a)  `trPr/tblHeader` 선언
        (b)  **내용이 있는 칸이 모두** 굵게 또는 음영

    ## `header_row` 와 다른 술어다. 합치지 않는다

    | | `header_row` | `heady_row` |
    |---|---|---|
    | 대상 칸 | **모든 칸** (빈 칸 포함) | **내용이 있는 칸만** |
    | 뒤 행 조건 | 나머지 행에 머리꼴이 없어야 참 | 없음 — 행 하나만 본다 |

    합치면 `header_row` 의 동작이 바뀌어 `col_label`(Materialize)과
    `separator_column`(DLA)의 판정이 움직인다. 둘은 **다른 질문**이다 —
    `header_row` 는 "이 표에 머리글이 있는가", `heady_row` 는 "이 행이
    머리꼴인가" 다.

    음영은 `tcPr/shd` **직접 선언**만 본다. `styles.py` 가 `tblStylePr`
    (표 스타일의 `firstRow` 조건부 서식)을 읽지 않으므로 이 판정은
    **하한**이다 — 실측 최대 +14표 (`TABLE_STAGE1_CRITERION.md` §15-3).
    """
    prop = row.props.get("trPr/tblHeader")
    if prop is not None and prop.val not in ("0", "false"):
        return True
    filled = [c for c in row.cells
              if _text_of(c).strip() or _pictured(c)]
    return bool(filled) and all(_bold_cell(c) or _shaded(c) for c in filled)


def _text_of(cell) -> str:
    out = []
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    out.append(_text_of(inner))
        elif isinstance(block, ir0.Sdt):
            for inner in block.blocks:
                if isinstance(inner, ir0.Paragraph):
                    out.append(inner.text)
    return "".join(out)


def _pictured(cell) -> bool:
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(i, (ir0.Drawing, ir0.Chart))
                   for i in block.inlines):
                return True
    return False


def header_row(table) -> bool:
    """바깥 표에 **머리글 행**이라는 근거가 있는가. 신호 (a) 또는 (b).

        (a)  첫 행에 `w:tblHeader` 선언
        (b)  첫 행의 모든 셀이 굵게 또는 음영 ∧ 나머지 행 중 그런 행이 없음

    신호 (c)(모든 행의 실효 셀 수가 같음)는 **쓰지 않는다** — 31/31 참이라
    변별력이 없다 (`12_table_block_cells.md`).

    근거가 없으면 첫 행은 그냥 첫 행이고, 그것을 머리글이라 부르는 것은
    추론이다.

    **읽는 자리가 둘이다.** Materialize 는 중첩 표 참조의 `col_label` 을 적을
    근거로 쓰고(없으면 비운다), `dla/tables.py` 는 구분자 열 판정의 **관계
    신호**로 쓴다(참이면 행·열 관계가 있으므로 풀지 않는다). 한 벌로 두는
    이유가 그것이다 — 두 벌이면 한쪽만 고쳐져 판정이 갈린다.
    """
    rows = table.rows
    if not rows:
        return False
    prop = rows[0].props.get("trPr/tblHeader")
    if prop is not None and prop.val not in ("0", "false"):
        return True

    def shaded(cell) -> bool:
        shd = cell.props.get("tcPr/shd")
        if shd is None:
            return False
        return not (shd.get("fill", "auto") in ("auto", "")
                    and shd.val in ("clear", "nil", ""))

    def bold(cell) -> bool:
        paras = [b for b in cell.blocks
                 if isinstance(b, ir0.Paragraph) and b.text.strip()]
        return bool(paras) and all(para_bold(p) for p in paras)

    def heady(row) -> bool:
        return bool(row.cells) and all(bold(c) or shaded(c)
                                       for c in row.cells)

    return heady(rows[0]) and not any(heady(r) for r in rows[1:])
