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
허용한다 — 걸치는 블록의 수와 가장 넓은 범위는 **측정 기록**이 가진다
(`05_external/results/Q82_row.txt` · 그 전은 `Q80_wide.txt`).

쪼개지 않는 이유는 블록마다 다르다.

- **문단** — 쪼개면 IR₀ 에 없는 잎이 생긴다. 잎은 IR₀ 에서만 온다
  (`materialize.py` 의 `_anchor` 가 적은 것과 같다 — I2 와 I4 가 동시에
  걸린다).
- **표** — 표는 그릇이라 나눌 수 있다 (D-130 · 나뉜 표). 그래도 쪽 경계에서는
  나누지 않는다 — 그 길은 사용자 결정이 기각했다 (D-108). D-48 이 기각한 머리
  중복 · 문맥 단절에 더해, 쪽 경계가 행 **안**에 드는 자리에서 나누면 행이
  깨진다 (Q-80 §9 측정 기록).

## 문서 첫 블록의 `pageBreakBefore` 는 경계가 아니다 (F-158)

첫 블록은 문서가 연 첫 쪽의 머리다 — 그 앞에 넘길 내용이 없으므로 그 블록의
`pageBreakBefore`(직접 · 스타일 사슬)는 쪽을 열지 않는다. 세면 1쪽이 비고 모든
쪽 번호가 하나씩 밀린다. 첫 블록 머리의 다른 신호는 그대로 센다 — 첫 글자 앞의
`w:br type="page"` 는 Word 도 빈 1쪽을 만든다. 표 · `Sdt` 블록의 안쪽 문단에
걸린 이 속성은 처음부터 경계를 만들지 않는다(`_break_before` 는 문단 블록만 본다).

## 표 칸 안의 수동 쪽 나눔은 경계가 아니다 (F-160)

Word 는 표 칸 안 문단의 `w:br type="page"` 로 쪽을 넘기지 않는다 — 칸 안의
자리(첫 글자 앞 · 글자 가운데 · 둘째 문단 머리 · 문단 끝)도, 같은 자리의 수도,
행 자리도, 표의 중첩 깊이도 가리지 않는다. 같은 꼴의 본문 문단 나눔은 하나씩
따른다 (Q-175 · 합성 시험 문서의 Word 쪽 수). 그래서 칸 안 문단(중첩 표의 칸 ·
칸 안 `Sdt` 도 칸 안이다)의 나눔은 경계의 세 길 — 블록 안 · 머리 접기(F-132) ·
다음 블록 머리(문단 끝 나눔) — 어디로도 보내지 않는다. 칸 안의 **캐시는 그대로
센다** — Word 가 그 자리에서 쪽을 넘겼다고 적은 관측이다. 칸 안
`pageBreakBefore` 는 처음부터 세지 않는다(위 절 — `_break_before` 는 문단
블록만 본다).

## 절 나눔 종류는 다음 절에서 읽는다 (F-104)

`w:sectPr` 은 자기 절의 **끝** 문단에 붙고, 그 안의 `w:type` 은 **이 절이
앞 절에 대해 어떻게 놓이는가**다 — 이 절이 시작할 때 쪽을 넘기는지다
(ECMA-376 Part 1 `w:type`). 그래서

    절 k 의 끝(블록 at_k) 뒤의 경계  =  절 k+1 의 w:type
                                     (마지막 부착 절이면 본문 끝 sectPr)

첫 절의 `w:type` 은 아무 경계도 정하지 않는다 — 앞 절이 없다. 본문 끝
`sectPr`(`Section.at == -1`)의 종류는 **마지막 절의 시작**, 곧 마지막 부착
절 뒤의 경계를 정한다. 본문 끝 **뒤**에는 내용이 없으므로 경계가 없다.
다음 절이 없는 부착 절(본문 끝 `sectPr` 이 없는 문서)은 경계를 만들지
않는다.

전에는 절 k **자신의** 종류로 at_k 뒤를 정했다. 이웃 절의 종류가 같으면 두
읽기가 같은 답을 내고, `continuous` 와 나누는 종류가 섞이면 한 절씩
어긋난다. 이 자리의 옛 머리말("마지막 절은 경계가 아니다")은 본문 끝
`sectPr` 의 수와 그 기본값 `nextPage` 의 수를 들어 **본문 끝의 종류는 쓰이지
않는다**고 적었다. 그 실측과 판단은 옛 읽기 위의 것이다 — 새 읽기에서 본문
끝 `sectPr` 의 종류는 마지막 부착 절 뒤의 경계를 정한다. 본문 끝 **뒤**에
경계가 없다는 것만 그대로다.
"""

from __future__ import annotations

import dataclasses
import fractions
import math
from typing import Dict, List, Optional, Tuple

from .. import grid as _grid
from .. import ir0

# 쪽을 나누지 않는 절 종류. `continuous` 는 같은 쪽에서 이어진다
NO_BREAK = ("continuous",)

# 이 규칙이 **어느 픽스처를 보고 만들어졌는가** (`tables.TUNED_ON` 과 같은 뜻)
TUNED_ON: Dict[str, Tuple[str, ...]] = {
    # 부착 `sectPr` 둘(`nextPage` · `continuous`)과 본문 끝 `continuous` 가 한
    # 문서에 있다. 다음 절의 종류로 읽으면(F-104) 절 경계가 없다 — 절 2 와
    # 본문 끝 절이 모두 `continuous` 다
    "section_break": ("L2_complex_spec body[82]", "L2_complex_spec body[89]"),
    # 캐시가 문단 머리와 문단 중간에 하나씩
    "cache_head_and_mid": ("sample body[7]", "sample body[29]"),
}


# `evidence` 를 사람이 읽을 한 줄로 이을 때 쓰는 구분자. **읽는 쪽은
# `sources` 를 봐야 한다** — 아래 주석의 사고가 그 때문에 났다
EVIDENCE_JOIN = " + "

# 캐시 원천의 이름. `_signals` 가 `page_marks[k]` 꼴로 적고 `_is_cache` 가
# 원천이 이 이름으로 시작하는지 본다 — 쓰는 쪽과 읽는 쪽이 한 이름을 본다
CACHE_EVIDENCE = "page_marks"


@dataclasses.dataclass(frozen=True)
class Boundary:
    """쪽 경계 하나. `I3-P` 는 (블록, 머리인가, 원천 `sources`) 와 차례로 견준다 (F-163).

    **원천은 `sources` 에 목록으로 담는다** (D-88). `evidence` 는 그것을
    한 줄로 이은 **표시용 값**이고 판정에 쓰면 안 된다.

    전에는 `evidence` 문자열만 있었다. 같은 자리에 원천이 둘 이상이면
    `sorted()` 가 순서를 정하므로 `page_marks[0] + sectPr@2 nextPage` 가
    되고, 앞부분으로 판정하는 쪽이 **절 경계를 통째로 놓쳤다** — F-38 이
    그 사고이고 제품이 아니라 검사기를 고쳐야 했다.
    """

    block: str        # 최상위 block 경로 (`body[N]`)
    inside: int       # 0 = 이 block 이 새 쪽에서 시작 · k≥1 = block 안 k 번째
    page: int         # 이 경계가 **여는** 쪽 번호
    source: str       # schema | cached
    sources: Tuple[str, ...] = ()     # 원천 목록 — **판정은 이것으로**

    @property
    def evidence(self) -> str:
        """표시용 한 줄. `sources` 에서 유도한다 — 두 곳에 담지 않는다."""
        return EVIDENCE_JOIN.join(self.sources)


@dataclasses.dataclass(frozen=True)
class PageLabel:
    """블록 하나의 쪽. `span` 은 걸친 범위다."""

    path: str
    page: int                       # 시작한 쪽
    span: Tuple[int, int]           # (시작, 끝). 같으면 한 쪽
    source: str


# on/off 의 "끔". **글자로 적는다** — `styles._OFF` 를 읽으면 그 상수를
# 바꾼 변이를 못 잡는다 (AGENTS §6.5)
_OFF = ("0", "false", "off")


def _break_before(block) -> bool:
    """실효 `pageBreakBefore` (PG-1 K · D-86).

    우선순위는 **문단 직접 지정 > 스타일 사슬**이다 (D-69 와 같은 꼴).
    문단이 `w:val="0"` 으로 **끈** 것을 스타일이 되살리면 안 되므로,
    문단 선언이 있으면 거기서 끝낸다.

    전에는 문단 직접만 보아 스타일이 건 쪽 나눔을 놓쳤다 — 실측 **켬 35 ·
    끔 3 · 4문서**이고 PG-1 이 "스타일 사슬 38" 로 센 것이 그 합이다.
    문단이 스타일을 덮는 경우는 **0건**이나 분기를 빼지 않는다 (D-79):
    덮는 문서를 만나면 스타일이 문단을 이기게 되어 조용히 틀린다.
    """
    if not isinstance(block, ir0.Paragraph):
        return False
    prop = block.props.get("pPr/pageBreakBefore")
    if prop is not None:
        return prop.val not in _OFF
    got = getattr(block.style, "page_break_before", None)
    return bool(got)


def _paragraphs(block, row=None, cell=None, seq=None, seat=None):
    """블록 안의 문단을 **문서 순서로**, 그 문단이 든 **(행, 칸) 자리**와 함께.

    표 셀과 `Sdt` 안까지 내려간다. 자리는 **가장 안쪽** 행·칸이다 — 중첩 표의
    칸에 든 문단은 그 안쪽 행에 속한다. 표 밖이면 둘 다 `None` 이고 **묶지
    않는다**는 뜻이다 (`_signals` 가 그렇게 읽는다).

    넷째 값은 그 칸의 **(표 자리, 행 번호, 격자 열 시작, 끝)** 이다 — 이웃한
    두 행을 견주는 `_carried` 가 쓴다. 격자 열은 `grid.spans` 가 잰다
    (`gridBefore` 에서 센다 — D-51). 표 밖이면 `None` 이다.

    자리를 글자로 만드는 이유는 `id()` 를 쓰지 않기 위함이다 — 같은 칸에 표가
    둘 있으면 자리가 겹치므로 표마다 번호를 매긴다 (`seq`).
    """
    if seq is None:
        seq = [0]
    if isinstance(block, ir0.Paragraph):
        yield block, row, cell, seat
        for item in block.inlines:
            if isinstance(item, ir0.Sdt):
                for inner in item.blocks:
                    yield from _paragraphs(inner, row, cell, seq, seat)
    elif isinstance(block, ir0.Table):
        seq[0] += 1
        here = "%s/t%d" % (cell or "", seq[0])
        for r, places in enumerate(_grid.spans(block)):
            at_row = "%s/r%d" % (here, r)
            for c, (start, end, cell_node) in enumerate(places):
                at_cell = "%s/c%d" % (at_row, c)
                for inner in cell_node.blocks:
                    yield from _paragraphs(inner, at_row, at_cell, seq,
                                           (here, r, start, end))
    elif isinstance(block, ir0.Sdt):
        for inner in block.blocks:
            yield from _paragraphs(inner, row, cell, seq, seat)


def _carried(found) -> set:
    """앞 행의 넘김을 이어 적은 행 — `(표 자리, 행 번호)` 의 집합 (F-144).

    쪽이 표의 한 행 가운데서 넘어가면 이어지는 칸은 그 행 **안**에 캐시를
    적고, 그 쪽에서 끝난 열은 **다음 행 칸의 첫 글자 앞**에 캐시를 적는다 —
    그 열에서 새 쪽에 처음 놓이는 글자가 거기 있기 때문이다. 그래서 행 r 에
    캐시가 있고 행 r+1 의 캐시가

        · **모두 칸의 첫 글자 앞**이고 (그 칸의 문단에서 글자가 나오기 전)
        · 행 r 에서 캐시가 난 칸들이 덮는 **격자 열과 겹치지 않으면**

    행 r+1 은 행 r 의 넘김을 이어 적은 것이다 — 새 넘김이 아니다. 열이 겹치면
    그 열이 다시 넘어간 것이고, 칸 가운데(앞 문단에 글자가 있는 문단의 머리
    포함)의 캐시는 그 칸이 쪽에 걸친 것이라 새 넘김이다. "문단 머리" 로 넓히면
    칸 가운데 문단의 머리에서 난 진짜 넘김까지 접는다.

    칸은 `_paragraphs` 의 자리와 같이 **가장 안쪽** 칸이다 — 칸 안에 든 표의
    글자는 그 표의 칸에 속한다. 판정은 **원래 캐시**로 한다 — 행 r 이 이미
    앞 행의 넘김을 이어 적은 행이어도 행 r+1 을 행 r 의 캐시와 견준다.
    """
    rows: Dict[Tuple[str, int], List[Tuple[bool, int, int]]] = {}
    texted: set = set()
    for para, _, at_cell, seat in found:
        if seat is None:
            continue
        here, r, start, end = seat
        for off in para.page_marks:
            lead = at_cell not in texted and not para.text[:off].strip()
            rows.setdefault((here, r), []).append((lead, start, end))
        if para.text.strip():
            texted.add(at_cell)
    out = set()
    for (here, r), below in rows.items():
        above = rows.get((here, r - 1))
        if (above and all(lead for lead, _, _ in below)
                and not _columns(above) & _columns(below)):
            out.add((here, r))
    return out


def _columns(marks) -> set:
    """캐시들이 난 칸이 덮는 격자 열."""
    return {col for _, start, end in marks for col in range(start, end)}


def _runless(block) -> bool:
    """런이 없는 문단인가 — 쪽 시작을 적을 자리가 없다 (F-105).

    IR₀ 에서 `inlines` 도 `page_marks` 도 없는 문단이다. 흔히 `sectPr` 만 든
    빈 문단이다. 표와 `Sdt` 는 문단이 아니므로 아니다.
    """
    return (isinstance(block, ir0.Paragraph) and not block.inlines
            and not block.page_marks)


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


def _lead(para: ir0.Paragraph) -> int:
    """첫 글자(공백 아닌 글자) 앞의 `w:br page` 수. 글자가 없으면 0 이다.

    글자는 `Paragraph.text` 와 같이 센다(`ir0.text_of`) — 캐시의 자리가 그
    글자 기준 offset 이다. 뒤에 글자가 없는 나눔은 세지 않는다.
    """
    count = 0
    for item in para.inlines:
        if isinstance(item, ir0.Break) and item.kind == "page":
            count += 1
        elif ir0.text_of(item).strip():
            return count
    return 0


def _signals(doc: ir0.Document, seats=None):
    """블록마다 (머리 신호들, 안쪽 신호들). 아직 쪽 번호를 매기지 않는다.

    `seats` 에 빈 사전을 주면 **최상위 표 블록**의 안쪽 신호마다 `(최상위 행
    번호, 행 머리인가)` 를 안쪽 신호와 같은 차례로 담는다 — 틈 추정(D-173)이
    캐시가 든 표를 행으로 가를 때 쓴다. 표의 안쪽 신호는 캐시뿐이다(칸 안
    나눔은 세지 않는다 — 아래). **행 머리**는 같은 넘김으로 묶인 캐시가 모두
    그 최상위 칸(칸 안 표의 칸도 바깥 칸에 든다)에서 글자보다 앞인 것이다 —
    그 행이 새 쪽에서 시작한다. 하나라도 글자 뒤면 그 행 가운데서 넘어갔다.

    **문단 머리의 쪽 나눔과 그 뒤 캐시는 한 넘김이다** (F-132). 첫 글자 앞의
    `w:br type="page"` 는 뒤에 글자가 있어 블록 안 신호가 되고, 같은 자리(글자
    자리 0)의 캐시는 블록 머리 신호가 된다 — 표본 꼴은 `w:br(page) →
    lastRenderedPageBreak → 글자` 다. Word 는 나눔이 연 쪽의 첫 글자 앞에
    캐시를 적으므로 둘을 따로 세면 한 번의 넘김이 두 쪽이 된다. 그래서 한
    문단에서 첫 글자 앞 나눔 수 L(블록 안으로 가는 것만)과 머리로 가는 캐시 수
    C₀ 가 1 ≤ C₀ ≤ L 이면 나눔 하나를 블록 안이 아니라 머리 신호로 보낸다 —
    머리 경계 하나에 선언과 캐시가 함께 실린다. C₀ > L 이면 캐시 하나는 나눔
    앞의 자연 넘김이라 접지 않고, 캐시가 없으면 그대로다. 머리에 선언(절 경계 ·
    `pageBreakBefore` · 앞 블록 끝 나눔)이 이미 있으면 접지 않는다 — 그 캐시는
    그 선언의 기록이고 선언 둘은 넘김 둘이다.

    **표 칸 안 문단의 나눔은 세지 않는다** (F-160 · 머리말). 그래서 이 접기는
    표 블록에서 일어나지 않는다 — 표 첫 칸 머리의 [나눔][캐시] 는 캐시 혼자
    머리 경계가 된다.
    """
    size = len(doc.body)
    head: Dict[int, List[Tuple[str, str]]] = {i: [] for i in range(size)}
    body: Dict[int, List[Tuple[str, str]]] = {i: [] for i in range(size)}

    # ── 절. 절 k 끝 뒤의 경계는 **절 k+1 의 종류**가 정한다 (F-104) ──
    #
    # `doc.sections` 는 본문 순서이고 본문 끝 절이 마지막이다. **`at == -1`
    # 은 건너뛴다** (본문 끝 — 뒤에 내용이 없다). 원천 글자는 경계 자리를
    # 댄 절과 종류를 댄 절을 함께 적는다 — 종류는 **마지막 낱말**이다
    # (`_kind_of` 가 그렇게 읽는다)
    for section, following in zip(doc.sections, doc.sections[1:]):
        if section.at < 0 or following.kind in NO_BREAK:
            continue
        nxt = section.at + 1
        if nxt < size:
            head[nxt].append(("schema", "sectPr@%d→%d %s"
                              % (section.at, following.at, following.kind)))

    for index, block in enumerate(doc.body):
        # ── pageBreakBefore. **실효값**이고 그 블록을 새 쪽에서 시작한다 ──
        #
        # **문서 첫 블록은 세지 않는다** (F-158). 첫 블록은 이미 첫 쪽의
        # 머리라 넘길 앞 내용이 없다 — Word 도 이 속성으로 빈 1쪽을 만들지
        # 않는다. 첫 블록 머리의 다른 신호(첫 글자 앞 나눔 · 캐시)는 그대로다
        got = _break_before(block)
        if got and index:
            head[index].append(("schema", "pageBreakBefore"))

        seen_text = False
        # ── 한 행 안의 **같은** 넘김을 하나로 묶는다 (F-68) ──
        #
        # Word 는 쪽 넘김이 지나간 **칸마다** 캐시를 적는다. 넘김 하나가
        # 캐시 여러 개가 되므로 캐시를 세면 쪽이 부푼다.
        #
        # 묶는 단위는 **(행, 그 칸 안에서 몇 번째인가)** 다.
        #   · 같은 행의 서로 다른 칸     하나로 묶는다
        #   · 한 칸 안에 둘 이상        각각 센다 — 그 칸 자신이 두 쪽에
        #                              걸친 것이다(높은 칸)
        #   · 서로 다른 행 · 표 밖       각각 센다
        #   · 다음 행이 앞 행의 넘김을   세지 않는다 — 그 행의 칸 안 순서 0
        #     이어 적은 것              캐시가 앞 행의 넘김이다 (F-144 ·
        #                              `_carried`)
        # 묶음마다 행 머리인가 — 한 칸짜리 목록이라 뒤 칸이 고쳐 쓴다(D-173)
        counted: Dict[Tuple[str, int], List[bool]] = {}
        nth: Dict[str, int] = {}
        texted: set = set()           # 글자가 이미 나온 최상위 칸
        found = list(_paragraphs(block))
        carried = _carried(found)
        for para, at_row, at_cell, seat in found:
            lane = "/".join(at_cell.split("/")[:4]) if at_cell else ""
            # ── 캐시가 갈 자리. **나눔보다 먼저** 정한다 — 아래 접기가 머리로
            # 가는 캐시 수를 본다. 경계에 싣는 차례는 그대로 나눔 다음이다 ──
            places: List[Tuple[bool, int, List[bool]]] = []
            for off in para.page_marks:
                mid = bool(para.text[:off].strip())
                first = [not mid and lane not in texted]
                if at_row is not None:
                    order = nth.get(at_cell, 0)
                    nth[at_cell] = order + 1
                    if order == 0 and seat[:2] in carried:
                        continue      # 앞 행의 넘김을 이 행이 이어 적었다
                    if (at_row, order) in counted:
                        # 같은 넘김을 다른 칸이 이미 적었다
                        counted[(at_row, order)][0] &= first[0]
                        continue
                    counted[(at_row, order)] = first
                # 앞에 글자가 있었으면 **이 블록 안**이고, 없으면 이
                # 블록이 새 쪽에서 시작한다. 0 단계가 센 `문단 머리
                # 2,050 / 문단 중간 472` 가 이 구분이다
                before = seen_text or mid
                places.append((before, off, first))
            # ── 수동 나눔. **표 칸 안 문단의 것은 세지 않는다** (F-160) ──
            #
            # Word 는 칸 안의 `w:br type="page"` 로 쪽을 넘기지 않는다
            # (머리말). 칸 안이면 나눔이 없는 것으로 읽어 세 길(블록 안 ·
            # 머리 접기 · 다음 블록 머리)을 함께 막는다. `at_row` 는 표 안
            # 어느 깊이의 문단이든 가장 안쪽 행이다(`_paragraphs`) — 칸 안
            # `Sdt` 의 문단도 같다. 캐시는 위에서 그대로 셌다
            count, trailing = ((0, False) if at_row is not None
                               else _page_break_in(para))
            opens = trailing and index + 1 < size
            # 첫 글자 앞 나눔 하나와 머리 캐시가 한 넘김이면 그 나눔을 머리로
            # 접는다 (F-132 · 머리말). 블록 안으로 가는 나눔만 센다
            lead = min(_lead(para), count - (1 if opens else 0))
            heads = sum(1 for before, _, _ in places if not before)
            fold = (1 <= heads <= lead
                    and not any(source == "schema"
                                for source, _ in head[index]))
            for k in range(count):
                last = (k == count - 1)
                if last and opens:
                    head[index + 1].append(("schema", 'br type="page"'))
                elif k == 0 and fold:
                    head[index].append(("schema", 'br type="page"'))
                else:
                    body[index].append(("schema", 'br type="page"'))
            # ── 캐시 ──
            for before, off, first in places:
                if before:
                    body[index].append(("cached", "%s[%d]"
                                        % (CACHE_EVIDENCE, off)))
                    if seats is not None and isinstance(block, ir0.Table):
                        seats.setdefault(index, []).append(
                            (int(at_row.split("/")[2][1:]), first))
                else:
                    head[index].append(("cached", "%s[0]" % CACHE_EVIDENCE))
            if para.text.strip():
                seen_text = True
                texted.add(lane)
        if seats is not None and index in seats:
            seats[index] = [(row, first[0]) for row, first in seats[index]]

    # ── 빈 문단을 사이에 둔 선언 경계와 캐시를 하나로 접는다 (F-105) ──
    #
    # 선언 경계가 연 블록이 **런 없는 문단**이면 Word 는 그 쪽 시작을 거기
    # 적지 못하고 **다음 런이 있는 블록 머리**에 캐시를 적는다. 그 캐시는
    # 같은 쪽 시작의 기록이므로 선언 경계에 접는다 — 같은 블록 머리에서
    # 선언이 이기는 것과 같은 결이다. 경계는 선언 자리에 남고 원천에 캐시가
    # 더해진다. 사이에 표나 런 있는 문단이 있으면 접지 않고, 다음 블록 머리에
    # 선언이 함께 있어도 접지 않는다 — 그 캐시는 그 선언의 기록이다
    for index in range(size):
        if not any(source == "schema" for source, _ in head[index]):
            continue
        later = index
        while later < size and _runless(doc.body[later]):
            later += 1
        if (index < later < size and head[later]
                and all(source == "cached" for source, _ in head[later])):
            head[index].extend(head[later])
            head[later] = []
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
                sources=tuple(sorted({e for _, e in head[index]}))))
            page_source = source
        start = page
        for order, (source, evidence) in enumerate(body[index], 1):
            page = _advance(page, "nextPage")
            bounds.append(Boundary(block=path, inside=order, page=page,
                                   source=source, sources=(evidence,)))
        marks.append(PageLabel(path=path, page=start, span=(start, page),
                               source=page_source))
    return tuple(marks), tuple(bounds)


# ── `P₁` — 추론을 더한다 (D-35·D-36) ───────────────────────────────────


@dataclasses.dataclass(frozen=True)
class Verdict:
    """문서 단위 신뢰도. `PAGE_CRITERION.md` §5·§6."""

    provenance: str       # cached | cached_low | estimated
    ce: float = 0.0       # 크로스 엔트로피
    tau: float = 0.0      # H_b(p̄) — 상수 예측기의 CE
    rate: float = 0.0     # p̄ — 그 문서의 경계당 쪽 나눔 비율
    # 판정에 쓴 머리 캐시 경계 수(`y_j = 1`). 0 이어도 캐시 문서일 수 있다 —
    # 캐시가 블록 안이나 선언 경계와 같은 자리에만 있으면 그렇다 (`refine`)
    cached: int = 0
    added: int = 0        # P₁ 이 **더한** 경계 수
    pages: int = 1        # 추정 쪽 수
    # 쪽 기하(`pgSz`)가 쓸 수 있는가. 거짓이면 **추정하지 않는다**
    geometry: bool = True


def _cached_heads(bounds) -> Dict[int, bool]:
    """block 번호 → 그 block 머리에 **캐시** 경계가 있는가.

    `y_j` 다. 기준 문서 §5 가 "`y_j` 는 캐시의 쪽 나눔 여부" 라고 정의한다 —
    선언 경계는 추정기가 맞혀야 할 대상이 아니므로 넣지 않는다.

    **선언과 같은 자리의 캐시도 넣지 않는다** — 그래서 `sources` 가 아니라
    `source` 로 본다 (`_has_cache` 와 다르다 · Q-112). 그 자리는 선언이
    나눈다. 그리고 `refine` 은 선언 경계의 `p_j` 를 높이로 계산한다 — 기준
    문서 §4 의 `p_j = 1-ε` 를 두지 않는다 — 그래서 선언이 쪽을 채우기 전에
    나눈 자리를 1 로 세면 판정이 캐시가 아니라 그 어긋남을 잰다.
    """
    out: Dict[int, bool] = {}
    for item in bounds:
        if item.inside != 0 or item.source != "cached":
            continue
        out[int(item.block[len("body["):-1])] = True
    return out


def _is_cache(item) -> bool:
    """원천에 캐시가 든 경계인가 — **캐시 경계** (D-88 · F-92).

    `source` 한 칸으로 보지 않는다 — 같은 자리의 선언과 합쳐지면 `source` 는
    `schema` 이고 캐시는 `sources` 에만 남는다. 캐시 문서인가(`_has_cache`)와
    꼬리가 어디서 시작하는가(`_tail_start`)를 이 눈 하나로 본다.
    """
    prefix = CACHE_EVIDENCE + "["
    return any(piece.startswith(prefix) for piece in item.sources)


def _has_cache(bounds) -> bool:
    """경계 **어디든**(머리 · 블록 안) 캐시 경계가 있는가. 캐시 문서인가를 가른다."""
    return any(_is_cache(item) for item in bounds)


def _tail_start(bounds) -> int:
    """추정을 시작하는 블록 — **마지막 캐시 경계 뒤**(꼬리)의 첫 블록 (D-156).

    캐시가 없으면 0 이다 — 문서 전체가 꼬리다. 마지막 캐시가 블록 머리면 그
    블록이고, 블록 안이면 **다음 블록**이다 — 그 블록에서 캐시 뒤에 남은
    높이는 모른다. 모르는 높이로 경계를 만들지 않는다.
    """
    last = max(((int(item.block[len("body["):-1]), item.inside)
                for item in bounds if _is_cache(item)), default=None)
    if last is None:
        return 0
    block, inside = last
    return block if inside == 0 else block + 1


# ── 틈 추정 (D-173) ─────────────────────────────────────────────────────


@dataclasses.dataclass
class _Unit:
    """틈 추정이 높이를 쌓는 낱개 — 최상위 블록 또는 가른 표의 행."""

    block: int
    row: Optional[int]        # 가른 표의 행. 가르지 않았으면 `None`
    height: int
    limit: int                # 그 블록이 속한 절의 쪽 높이
    head: bool = False        # P₀ 경계가 이 단위 머리에 있다
    cached: bool = False      # 그 머리 경계에 캐시가 실렸다
    bounds: int = 0           # 이 단위에 든 P₀ 안쪽 경계 수 (행 머리 포함)
    inner: int = 0            # 그 가운데 단위 머리가 아닌 것


def _units(doc: ir0.Document, tall, box, scale) -> List[_Unit]:
    """단위 열 — 최상위 블록. 안에 캐시 경계가 있는 최상위 표는 행으로 가른다.

    행 높이는 그 표의 행 높이 열(`heights.row_heights`)이다. 다단이 아닌
    문서에서만 부른다 — 행 높이를 단 수로 나누지 않는다.
    """
    from . import heights as _heights

    seats: Dict[int, List[Tuple[int, bool]]] = {}
    head, body = _signals(doc, seats)
    decl = _heights.declarations(doc)
    out: List[_Unit] = []
    for index, block in enumerate(doc.body):
        frame = box.get(index, _heights.Frame(height=1, width=1))
        opened = bool(head[index])
        cached = any(source == "cached" for source, _ in head[index])
        if index not in seats:
            out.append(_Unit(index, None, tall[index], frame.height, opened,
                             cached, len(body[index]), len(body[index])))
            continue
        first = len(out)
        out.extend(_Unit(index, row, high, frame.height) for row, high
                   in enumerate(_heights.row_heights(block, frame, scale,
                                                     decl)))
        out[first].head = opened
        out[first].cached = cached
        for row, lead in seats[index]:
            unit = out[first + row]
            unit.bounds += 1
            if lead:
                unit.head = unit.cached = True
            else:
                unit.inner += 1
    return out


def _gaps(units: List[_Unit], tail_at: int) -> List[Tuple[int, int]]:
    """틈 — 이웃한 두 P₀ 경계 사이의 단위들 `(첫, 끝)`.

    안에 P₀ 경계가 있는 단위는 어느 틈에도 들지 않는다 — 그 단위에서 경계
    앞뒤로 높이가 어떻게 갈리는지 모른다. 꼬리가 시작하는 단위에서도 끊는다.
    """
    out: List[List[int]] = []
    current = None
    for at, unit in enumerate(units):
        if unit.inner:
            current = None
            continue
        if unit.head or current is None or at == tail_at:
            current = [at, at]
            out.append(current)
        current[1] = at
    return [(first, last) for first, last in out]


def _ratio(units: List[_Unit], first: int, last: int) -> fractions.Fraction:
    """틈의 추정 높이 r — 단위 높이 ÷ 그 절의 쪽 높이의 합 (쪽)."""
    return sum((fractions.Fraction(unit.height, unit.limit)
                for unit in units[first:last + 1]), fractions.Fraction(0))


def _median(values):
    ordered = sorted(values)
    mid = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[mid]
    return (ordered[mid - 1] + ordered[mid]) / 2


def _gap_fill(doc: ir0.Document, bounds, tall, box, scale):
    """`(단위 열, 넣을 자리)` — 자리는 `(단위 차례, 단위 머리인가, 원천)` 이다.

    **범위** — 다단 구역이 없고(단 수 2 이상인 절에 든 블록이 하나도 없다)
    한 쪽 구간이 **둘 이상**인 문서. 한 쪽 구간은 두 끝이 모두 단위 머리인
    캐시 경계 사이의 틈이고, 캐시가 맞다면 그 틈은 쪽 하나다. R 은 그 r 의
    중위 — 이 문서의 추정기가 한 쪽을 몇 쪽으로 세는가다.

    **넣는 틈** — 꼬리 앞(마지막 캐시 앞 · 마지막 캐시 뒤 같은 표의 남은 행)의
    틈 가운데 r 이 한 쪽을 넘는 것. 한 쪽을 넘는 틈에는 넘김이 하나 이상 있다.
    1 은 r 의 단위이고 조절한 문턱이 아니다. 경계 수는 r / R 의 반올림(반을
    올린다)에서 하나를 뺀 것이고, 자리는 틈의 높이를 경계 수 + 1 개의 같은
    몫으로 나누는 곳 — 그 몫의 끝을 넘는 단위의 머리, 그 단위가 틈의 첫
    단위이거나 같은 단위에서 둘째부터면 단위 안이다.
    """
    if any(frame.columns >= 2 for frame in box.values()):
        return [], []
    units = _units(doc, tall, box, scale)
    tail = _tail_start(bounds)
    tail_at = next((at for at, unit in enumerate(units) if unit.block >= tail),
                   len(units))
    gaps = _gaps(units, tail_at)
    ones = [_ratio(units, first, last) for first, last in gaps
            if units[first].cached and last + 1 < len(units)
            and units[last + 1].cached]
    if len(ones) < 2:
        return units, []
    told = _median(ones)
    if told <= 0:
        return units, []
    placed = []
    for first, last in gaps:
        if first >= tail_at:
            continue
        height = _ratio(units, first, last)
        if not height > 1:
            continue
        count = max(math.floor(height / told + fractions.Fraction(1, 2)) - 1,
                    0)
        share = height / (count + 1)
        total = fractions.Fraction(0)
        nth = 1
        for at in range(first, last + 1):
            total += fractions.Fraction(units[at].height, units[at].limit)
            fresh = True
            while nth <= count and total > share * nth:
                placed.append((at, fresh and at != first,
                               "gap %d/%d" % (nth, count + 1)))
                fresh = False
                nth += 1
    return units, placed


def _merge(bounds, extra, units: List[_Unit], placed) -> List[Boundary]:
    """P₀ 경계 · 꼬리의 추정 경계 · 틈의 추정 경계를 문서 차례로 잇는다.

    블록마다 머리 경계 하나와 안쪽 경계 열이다. 꼬리의 경계는 P₀ 경계가 없는
    자리에만 생기므로 블록 차례로 놓으면 된다. 틈의 경계가 든 블록은 단위
    차례로 잇는다 — 단위마다 [그 단위 머리의 추정 경계] · [그 단위의 P₀ 안쪽
    경계] · [그 단위 안의 추정 경계] 다. 가른 표의 첫 행이 아닌 행 머리는 표
    안 경계다. 안쪽 경계의 번호(`inside`)는 그 블록 안 차례다 — 앞에 추정
    경계가 끼면 뒤 P₀ 경계의 번호가 밀린다. 쪽 번호는 부른 쪽이 다시 매긴다.
    """
    lead: Dict[int, Boundary] = {}
    inner: Dict[int, List[Boundary]] = {}
    for item in tuple(bounds) + tuple(extra):
        index = int(item.block[len("body["):-1])
        if item.inside:
            inner.setdefault(index, []).append(item)
        else:
            lead[index] = item
    added: Dict[int, List[Tuple[bool, str]]] = {}
    for at, is_head, text in placed:
        added.setdefault(at, []).append((is_head, text))
    for index in sorted({units[at].block for at in added}):
        path = "body[%d]" % index
        old = inner.get(index, [])
        new: List[Boundary] = []
        for at, unit in enumerate(units):
            if unit.block != index:
                continue
            here = added.get(at, ())
            for is_head, text in here:
                if not is_head:
                    continue
                bound = Boundary(block=path, inside=0, page=0,
                                 source="estimated", sources=(text,))
                if unit.row:
                    new.append(bound)
                else:
                    lead[index] = bound
            new.extend(old[:unit.bounds])
            old = old[unit.bounds:]
            new.extend(Boundary(block=path, inside=0, page=0,
                                source="estimated", sources=(text,))
                       for is_head, text in here if not is_head)
        inner[index] = [dataclasses.replace(bound, inside=order)
                        for order, bound in enumerate(new, 1)]
    merged: List[Boundary] = []
    for index in sorted(set(lead) | set(inner)):
        if index in lead:
            merged.append(lead[index])
        merged.extend(inner.get(index, ()))
    return merged


def refine(doc: ir0.Document, bounds, scale):
    """`(pages1, bounds1, Verdict)`.

    ## 더하기만 한다 (`I3-P`)

    `B₀ ⊆ B₁` 다 — `P₀` 의 경계를 **옮기거나 지우지 않는다** (D-36). 그래서
    `CE ≥ τ` 여도 캐시가 남고 `cached_low` 표시만 붙는다. 추정기가 캐시를
    덮을 수 없는 것이 코드로 보장된다.

    ## 꼬리는 캐시 없는 문서와 같은 길로 (D-156)

    추정 경계는 **꼬리**, 곧 마지막 캐시 경계 뒤에서 캐시 없는 문서와 **같은
    길**로 더하고 시작 자리만 다르다 (`_tail_start`). Word 가 쪽을 다 매기기
    전에 저장한 문서는 캐시가 앞부분에만 있다 — 꼬리는 관측이 없는 구간이다.
    캐시가 없는 문서는 문서 전체가 꼬리다.

    ## 마지막 캐시 앞은 한 쪽을 넘는 틈에만 (D-173)

    캐시는 표 안 행 사이 넘김 등에서 빠진다 — 그러면 두 캐시 경계 사이가 여러
    쪽인데 경계가 없다. 꼬리 앞(마지막 캐시 앞 · 마지막 캐시 뒤 같은 표의 남은
    행)의 이웃한 두 P₀ 경계 사이의 틈 가운데 **추정 높이가 한 쪽을 넘는 것**에
    그 문서의 한 쪽 구간에서 끌어낸 몫만큼 추정 경계를 넣는다 (`_gap_fill`).
    한 쪽 안의 틈에는 넣지 않는다 — 넣으면 맞던 문서를 깼다.

    **다단 구역이 있는 문서와 한 쪽 구간이 하나 이하인 문서는 범위 밖이다**
    — 마지막 캐시 앞을 메우지 않는다. 고친 것이 아니라 비켜 간 것이다:
    다단에서는 단 넘김 캐시와 쪽 넘김 캐시를 가르지 못하고(F-145), 한 구간에서
    몫을 끌어내면 흔들린다(F-146).

    **캐시 경계는 원천(`sources`) 어디든 캐시가 든 경계다** (`_is_cache` ·
    D-88 · F-92). 머리만 보지 않는다. 캐시가 블록 안에만 있거나, 선언
    경계와 같은 자리여서 `source` 가 `schema` 로 합쳐진 문서도 캐시 문서다 —
    전에는 그런 문서를 "캐시 없음" 으로 읽고 캐시 경계 위에 추정 경계를 겹쳐
    더했다.

    ## 판정은 머리 캐시로만 한다

    `CE`·`τ` 의 `y_j` 는 지금처럼 `_cached_heads` 다. 캐시 문서인데 그것이
    0 이면 **판정할 자료가 없다** — 그때 provenance 는 `cached` 다. 닫힌 집합
    `cached | cached_low | estimated` 안에서 고른 것이다. `estimated` 는 캐시가
    없다는 뜻이라 틀리고, `cached_low` 는 `CE ≥ τ` 를 **재서 얻은** 표시인데
    `y_j` 가 모두 0 이면 `τ = H_b(0) = 0` 이라 어떤 문서든 그쪽으로 떨어진다 —
    판정이 아니라 식의 퇴화다. 캐시를 쓴다는 기본(기준 문서 §6)이 남는다.

    꼬리와 틈에 추정 경계를 더해도 판정은 그대로다 — 캐시 문서는 `cached` 나
    `cached_low` 이고, 꼬리와 틈에서 더한 경계 수는 `added` 가 말한다.

    ## 걸친 블록의 넘김도 경계다

    추정기가 블록이 쪽 높이를 넘는다고 세면, 넘어가는 자리마다 **블록 안
    경계**(`inside ≥ 1` · `estimated`)를 더한다 (F-93). 쪽 번호는 아래에서
    경계만으로 다시 매기므로, 경계로 남기지 않은 넘김은 사라진다 — 걸친
    블록이 한 쪽으로 나오고 그 뒤의 쪽 번호가 모두 작았다. `inside` 는 캐시의
    블록 안 경계와 같은 뜻이다 — 그 블록 안 k 번째 쪽 넘김이고 `page` 는
    그것이 여는 쪽이다.

    `P₀` 의 블록 안 경계(선언된 `w:br`)가 이미 있는 블록에는 더하지 않는다.
    추정기는 블록 안의 자리를 모르므로 추정 넘김을 선언 경계와 한 줄의
    순서로 셀 수 없다 — 그 블록의 넘김은 선언이 맡는다.
    """
    from . import heights as _heights

    tall = _heights.heights(doc, scale)
    box = _heights.frames(doc)
    step = _heights.line_scale(doc, scale)
    truth = _cached_heads(bounds)
    head = {int(b.block[len("body["):-1]) for b in bounds if b.inside == 0}

    # ── 경계 확률. 누적 높이는 **선언·캐시 경계에서 0 으로 돌아간다** ──
    probs: List[float] = []
    marks: List[bool] = []
    cumulative = 0
    for index in range(1, len(doc.body)):
        page = box.get(index, _heights.Frame(height=1, width=1)).height
        cumulative += tall[index - 1]
        if index in head:
            probs.append(_heights.probability(cumulative, page, step))
            marks.append(bool(truth.get(index)))
            cumulative = 0
        else:
            probs.append(_heights.probability(cumulative, page, step))
            marks.append(False)

    count = sum(1 for m in marks if m)
    rate = count / len(marks) if marks else 0.0
    ce = _heights.cross_entropy(probs, marks)
    tau = _heights.binary_entropy(rate)

    if count:
        kind = "cached" if ce < tau else "cached_low"
    elif _has_cache(bounds):
        kind = "cached"           # 판정할 `y_j` 가 없다 — 머리말
    else:
        kind = "estimated"

    # ── 추정 경계. **꼬리(마지막 캐시 뒤)에서, 기하가 있을 때만 더한다** ──
    #
    # 캐시가 없는 문서는 문서 전체가 꼬리다 — 머리말 "꼬리는 캐시 없는
    # 문서와 같은 길로".
    # `pgSz` 가 없으면 `H` 가 1 twip 이 되어 블록마다 경계가 생긴다 —
    # 실측으로 `task_list.docx` 의 목록 7 항목이 7 쪽이 됐다. 기하 없이
    # 추정하는 것은 추정이 아니라 잡음이다
    usable = all(f.usable for f in box.values()) if box else False
    extra: List[Boundary] = []
    units: List[_Unit] = []
    placed: List[Tuple[int, bool, str]] = []
    if usable:
        # `P₀` 의 블록 안 경계가 이미 있는 블록 — 추정 넘김을 더하지 않는다
        split = {int(b.block[len("body["):-1]) for b in bounds if b.inside}
        page_no = 1
        filled = 0
        for index in range(_tail_start(bounds), len(doc.body)):
            limit = box.get(index, _heights.Frame(height=1,
                                                  width=1)).height
            if index in head:
                filled = 0
                page_no = max(page_no,
                              next(b.page for b in bounds
                                   if b.inside == 0
                                   and b.block == "body[%d]" % index))
            elif filled and filled + tall[index] > limit:
                # **블록은 시작한 쪽에 속한다** — 넘치면 다음 쪽으로 민다
                page_no += 1
                extra.append(Boundary(
                    block="body[%d]" % index, inside=0, page=page_no,
                    source="estimated",
                    sources=("height %d+%d>%d" % (filled, tall[index],
                                                  limit),)))
                filled = 0
            filled += tall[index]
            # 한 블록이 쪽 높이를 넘으면 그 블록이 여러 쪽에 걸친다. 넘어가는
            # 자리마다 **블록 안 경계**로 남긴다 — 머리말 "걸친 블록의 넘김도
            # 경계다"
            inside = 0
            while filled > limit:
                page_no += 1
                if index not in split:
                    inside += 1
                    extra.append(Boundary(
                        block="body[%d]" % index, inside=inside,
                        page=page_no, source="estimated",
                        sources=("height %d>%d" % (filled, limit),)))
                filled -= limit
        # 꼬리 앞의 틈 — 한 쪽을 넘는 것에만 (D-173 · 머리말)
        units, placed = _gap_fill(doc, bounds, tall, box, scale)

    merged = _merge(bounds, extra, units, placed)
    # 쪽 번호를 다시 매긴다 — 더한 경계가 끼어들었다. 절 종류는 **원천 목록의
    # 조각**에서 읽는다. 이은 표시 글자(`evidence`)의 머리로 읽으면 절 원천이
    # 다른 원천과 합쳐진 경계에서 `sectPr@…` 가 머리에 오지 않아 `oddPage` ·
    # `evenPage` 를 잃는다 (F-107 · D-88)
    page_no = 1
    renumber: List[Boundary] = []
    for item in merged:
        page_no = _advance(page_no, _kind_of([(item.source, piece)
                                              for piece in item.sources]))
        renumber.append(dataclasses.replace(item, page=page_no))
    opened = {b.block: b for b in renumber if b.inside == 0}

    pages1: List[PageLabel] = []
    page_no = 1
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        if path in opened:
            page_no = opened[path].page
            source = opened[path].source
        elif pages1:
            source = pages1[-1].source
        else:
            source = "schema"
        inside = [b for b in renumber if b.block == path and b.inside]
        end = inside[-1].page if inside else page_no
        pages1.append(PageLabel(path=path, page=page_no, span=(page_no, end),
                                source=source))
        page_no = end

    told = Verdict(provenance=kind, ce=ce, tau=tau, rate=rate,
                   cached=count, added=len(extra) + len(placed),
                   pages=max((m.span[1] for m in pages1), default=1),
                   geometry=usable)
    return tuple(pages1), tuple(renumber), told
