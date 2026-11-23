# -*- coding: utf-8 -*-
"""`P₀` — 사실과 캐시만으로 쪽 영역을 매긴다 (D-35).

## 왜 Parse 가 아닌가

쪽 번호를 매기는 데 **정책**이 들어간다 — 수동 나눔과 캐시의 중복 제거,
`oddPage` 의 빈 쪽, 블록 귀속. `AGENTS.md` §4 가 reader 에게 정책 판단을
금지하므로 Parse 는 **자리만** 적고(`page_marks` · `Section.kind`·`at`)
여기가 영역을 매긴다.

## 추론을 하지 않는다

    사실 (schema)   w:br page · pageBreakBefore · sectPr/w:type
    관측 (cached)   Paragraph.page_marks

높이 추정과 크로스 엔트로피 판정은 `P₁` 의 일이다. `P₀` 의 경계는
`I3-P`(`B₀ ⊆ B₁`)로 보호된다 — `P₁` 이 **더하기만** 한다 (D-36).

## 블록은 시작한 쪽에 속한다

쪽 경계가 문단이나 표 중간에 있어도 **블록을 쪼개지 않는다.** 그 블록은
통째로 시작한 쪽에 속하고, 걸친 범위를 `span` 에 남긴다. 번호 건너뜀을
허용한다 — 실측으로 두 쪽 이상 걸치는 블록이 358 개이고 최대 **211 쪽**이다.

쪼개지 않는 이유는 `materialize.py` 의 `_anchor` 가 적어 둔 것과 같다 —
IR₀ 에 없는 노드가 생기면 I2 와 I4 가 동시에 걸린다.

## 마지막 절은 경계가 아니다

본문 끝 `sectPr`(`Section.at == -1`)은 **뒤에 내용이 없다.** 실측: 전체
`sectPr` 487 개 중 본문 끝이 307 개이고, 그중 275 개가 `w:type` 선언이
없어서 기본값 `nextPage` 다. 경계로 쓰면 **307 문서 전부가 쪽 하나씩
과다**해진다. `끝 · nextPage` 5 건은 선언이 **명시적으로** 있는데도
경계가 아니다.
"""

from __future__ import annotations

import dataclasses
from typing import Dict, List, Tuple

from .. import ir0

# 쪽을 나누지 않는 절 종류. `continuous` 는 같은 쪽에서 이어진다
NO_BREAK = ("continuous",)

# 이 규칙이 **어느 픽스처를 보고 만들어졌는가** (`tables.TUNED_ON` 과 같은 뜻)
TUNED_ON: Dict[str, Tuple[str, ...]] = {
    # 부착 `sectPr` 둘(`nextPage` · `continuous`)이 한 문서에 있다
    "section_break": ("L2_complex_spec body[82]", "L2_complex_spec body[89]"),
    # 캐시가 문단 머리와 문단 중간에 하나씩
    "cache_head_and_mid": ("sample body[7]", "sample body[29]"),
}


@dataclasses.dataclass(frozen=True)
class Boundary:
    """쪽 경계 하나. `I3-P` 가 `(block, inside)` 로 집합 비교를 한다."""

    block: str        # 최상위 block 경로 (`body[N]`)
    inside: int       # 0 = 이 block 이 새 쪽에서 시작 · k≥1 = block 안 k 번째
    page: int         # 이 경계가 **여는** 쪽 번호
    source: str       # schema | cached
    evidence: str


@dataclasses.dataclass(frozen=True)
class PageLabel:
    """블록 하나의 쪽. `span` 은 걸친 범위다."""

    path: str
    page: int                       # 시작한 쪽
    span: Tuple[int, int]           # (시작, 끝). 같으면 한 쪽
    source: str


def _paragraphs(block):
    """블록 안의 문단을 **문서 순서로**. 표 셀과 `Sdt` 안까지 내려간다."""
    if isinstance(block, ir0.Paragraph):
        yield block
        for item in block.inlines:
            if isinstance(item, ir0.Sdt):
                for inner in item.blocks:
                    yield from _paragraphs(inner)
    elif isinstance(block, ir0.Table):
        for row in block.rows:
            for cell in row.cells:
                for inner in cell.blocks:
                    yield from _paragraphs(inner)
    elif isinstance(block, ir0.Sdt):
        for inner in block.blocks:
            yield from _paragraphs(inner)


def _page_break_in(para: ir0.Paragraph) -> Tuple[int, bool]:
    """(문단 안 `w:br page` 수, 마지막 것 뒤에 글자가 있는가).

    뒤에 글자가 없으면 그 나눔은 **다음 블록을 연다.** 있으면 이 블록
    안이다 — 0 단계 실측에서 `직전 블록이 수동으로 끝남` 이 169 건이다.
    """
    count = 0
    trailing = False
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            count += 1
            trailing = True
        elif isinstance(item, ir0.Run) and item.text.strip():
            trailing = False
    return count, trailing


def _signals(doc: ir0.Document):
    """블록마다 (머리 신호들, 안쪽 신호들). 아직 쪽 번호를 매기지 않는다."""
    size = len(doc.body)
    head: Dict[int, List[Tuple[str, str]]] = {i: [] for i in range(size)}
    body: Dict[int, List[Tuple[str, str]]] = {i: [] for i in range(size)}

    # ── 절. **`at == -1` 은 건너뛴다** (본문 끝 — 뒤에 내용이 없다) ──
    for section in doc.sections:
        if section.at < 0 or section.kind in NO_BREAK:
            continue
        nxt = section.at + 1
        if nxt < size:
            head[nxt].append(("schema", "sectPr@%d %s"
                              % (section.at, section.kind)))

    for index, block in enumerate(doc.body):
        # ── pageBreakBefore. 문단 선언이고 그 블록을 새 쪽에서 시작한다 ──
        if (isinstance(block, ir0.Paragraph)
                and "pPr/pageBreakBefore" in block.props):
            prop = block.props["pPr/pageBreakBefore"]
            if prop.val not in ("0", "false"):
                head[index].append(("schema", "pageBreakBefore"))

        seen_text = False
        for para in _paragraphs(block):
            # ── 수동 나눔 ──
            count, trailing = _page_break_in(para)
            for k in range(count):
                last = (k == count - 1)
                if last and trailing and index + 1 < size:
                    head[index + 1].append(("schema", 'br type="page"'))
                else:
                    body[index].append(("schema", 'br type="page"'))
            # ── 캐시 ──
            for off in para.page_marks:
                # 앞에 글자가 있었으면 **이 블록 안**이고, 없으면 이
                # 블록이 새 쪽에서 시작한다. 0 단계가 센 `문단 머리
                # 2,050 / 문단 중간 472` 가 이 구분이다
                before = seen_text or bool(para.text[:off].strip())
                if before:
                    body[index].append(("cached", "page_marks[%d]" % off))
                else:
                    head[index].append(("cached", "page_marks[0]"))
            if para.text.strip():
                seen_text = True
    return head, body


def _advance(page: int, kind: str) -> int:
    """다음 쪽. `oddPage` 는 **다음 홀수 쪽까지** 민다 — 빈 쪽이 생긴다."""
    page += 1
    if kind == "oddPage" and page % 2 == 0:
        page += 1
    elif kind == "evenPage" and page % 2 == 1:
        page += 1
    return page


def _kind_of(signals) -> str:
    """머리 신호 중 **절 종류**. 없으면 `nextPage` 와 같이 1 쪽만 민다."""
    for _, evidence in signals:
        if evidence.startswith("sectPr@"):
            return evidence.rsplit(" ", 1)[-1]
    return "nextPage"


def label(doc: ir0.Document):
    """`(PageLabel 열, Boundary 열)`. 문서 순서다."""
    head, body = _signals(doc)
    marks: List[PageLabel] = []
    bounds: List[Boundary] = []
    page = 1
    # 첫 쪽은 경계가 열지 않는다 — 문서가 시작한 것이고 사실이다
    page_source = "schema"
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if head[index]:
            # **중복 제거.** 같은 자리의 신호를 하나로 접는다. `schema` 가
            # 이긴다 — 선언이 관측보다 강하다 (I3 과 같은 결)
            kinds = sorted({s for s, _ in head[index]})
            source = "schema" if "schema" in kinds else "cached"
            page = _advance(page, _kind_of(head[index]))
            bounds.append(Boundary(
                block=path, inside=0, page=page, source=source,
                evidence=" + ".join(sorted({e for _, e in head[index]}))))
            page_source = source
        start = page
        for order, (source, evidence) in enumerate(body[index], 1):
            page = _advance(page, "nextPage")
            bounds.append(Boundary(block=path, inside=order, page=page,
                                   source=source, evidence=evidence))
        marks.append(PageLabel(path=path, page=start, span=(start, page),
                               source=page_source))
    return tuple(marks), tuple(bounds)
