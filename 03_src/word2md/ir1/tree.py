# -*- coding: utf-8 -*-
"""태그 열을 **재귀 묶어** 논리 트리를 만든다.

입력은 `dla.refined.build` 가 낸 평면 열이다 — 문서 순서이고 노드마다 태그가
하나다. 그래서 이 모듈은 조인을 하지 않고 **묶기만** 한다.

## 규칙 — 태그와 인접성만 본다

    그림·차트·표 + 인접 캡션      →  figure | table 묶음
    풀리는 표 + 인접 캡션          →  묶음 없음 — 칸의 내용을 바깥 열에 펼친다
    표의 꺼내는 가장자리 행        →  표 묶음 앞 · 뒤 — row 묶음 (제목 하나면 그 잎)
    표를 나누는 행                 →  표 묶음(조각) 사이 — 꺼낸 행과 같은 꼴
    닻 문단 하나에 붙은 글상자 블록  →  box_group 묶음 — 상자마다 box 묶음
    연속한 같은 갈래 목록 항목      →  list 묶음 (상자 안에서는 상자 안에서)
    제목(수준 n) + 뒤따르는 것     →  section 묶음 (수준 n 이하 제목에서 닫힘)
                                   글자 없는 제목 · 문서 제목은 절을 열지 않는다
                                   절은 문서 본문에서만 — 칸 안 제목은 잎이다

## 배치 표 해체는 여기서 한다 (D-145)

풀리는 표(D-91 로 풀리는 퇴화 표 · 격자 · 키-값 표)는 IR₁ 에서 표가 아니다.
표 묶음을 만들지 않고 캡션과 칸의 내용을 **놓인 순서 그대로** 바깥 열에
펼친다. 그래서 그 안의 제목이 바깥 열의 절 세우기(`_nest`)에 들어가 문서
절을 연다. 표 노드 자신은 **자리 표시 잎**으로 남는다 — 버리면 잎 불변식이
깨진다. 무엇을 풀지는 DLA 가 정했다 (`_unwrapped` 는 그 표시만 읽는다).

## 가장자리 전폭 행 꺼내기도 여기서 한다 (D-146)

표로 남는 표의 맨 앞 · 맨 뒤 전폭 행 가운데 **꺼내는 행**(R1 계획의
`r1_cut`)은 IR₁ 에서 표 밖이다. 그 행의 칸 내용을 표 묶음 **앞 · 뒤**에
놓인 순서 그대로 둔다 — 행 하나가 `row` 묶음 하나다. 표 묶음에는 남는
행만 남는다. 행에 노드가 **하나뿐이고 그것이 절을 여는 제목**이면 묶지
않고 그 잎을 둔다 — 본문 제목이므로 바깥 열의 `_nest` 에서 절을 연다
(D-74 · F-30 의 "칸에 문단이 하나일 때만 제목"). 꺼낸 행의 칸은 칸마다
절을 세우지 않는다.

잎 순서는 바꾸지 않는다 (I1′ (c)). 그래서 앞 토막을 꺼내면 **표 노드와
앞 캡션도** 표 묶음 앞에 놓이고, **버리는 행**(`r1_drop`)은 꺼낸 행과 표
가장자리 사이에 있을 때만 함께 나간다 — 나머지 버리는 행은 표 묶음에
남는다. 어느 행을 꺼낼지는 Materialize 의 R1 계획이 정했다 (`_taken` 은
그 표시만 읽는다).

## 표 나누기도 여기서 한다 (D-130)

나누는 표(R1 계획의 `r1_split`)는 IR₁ 에서 **표 묶음 여럿**이다 — 조각
하나가 표 묶음 하나이고, 나누는 행은 조각 **사이**에 꺼낸 행과 같은 꼴로
놓인다(행 하나가 `row` 묶음 하나 · 절을 여는 제목 하나뿐이면 그 잎 — 본문
제목이다). **조각은 담는 행을 밝힌다**(`Group.rows`) — 조각은 나누는 묶음
사이의 행 가운데 표 묶음 밖으로 꺼내지 않은 것 전부다(잎이 없는 행도). 표
노드와 앞 캡션은 첫 조각에, 뒤 캡션은 마지막 조각 끝에 둔다 — 잎 순서
그대로다. 어디서 나눌지는 Materialize 의 R1 계획이 정했다.

글자를 읽지 않고 임계값도 없다.

## 글상자 묶기도 여기서 한다 (D-138)

닻 문단 하나에 붙은 글상자 블록(IR₀ 의 `origin="textbox"` · `anchor` · `box`
— 정제 노드의 `box`)은 IR₁ 에서 **상자 묶음**(`box_group`) 하나이고 그 아래
**상자**(`box`)가 XML 순서로 하나씩이다 (회의록 §7-4 `BoxGroup → Box⁺ ·
Box → Block*`). 묶음의 머리는 닻 문단 경로, 상자의 머리는 첫 member 의 경로,
상자의 `detail` 은 상자 번호다. 상자 안의 목록은 상자 안에서 묶는다. 셋을
지킨다 —

    ㉠ **캡션 짝짓기가 먼저다.** 상자 안 캡션이 상자 밖 대상을 가리키면 그
       캡션은 대상과 짝을 지어 상자를 떠난다. 짝지은 묶음은 머리(대상)의
       자리를 따른다
    ㉡ **M 의 이동 뒤 열에서 묶는다.** M4 가 꺼낸 중첩 표는 닻과 같은
       컨테이너에 있지 않으므로 상자 밖이다 (`_box_of`)
    ㉢ 표 칸 안의 묶음도 묶는다 — 목록으로 낼지는 ℓ 이 정한다

## 재귀가 두 방향이다

**세로** — section 안에 section 이 들어간다 (수준 비교).
**가로** — 표의 셀 안에서 같은 묶음을 다시 돈다. 노드의 `parent` 가 컨테이너
경로이므로 컨테이너별로 나눠 돌리면 된다. 실측: 선언된 캡션 20 개 중 5 개가
셀 안이다. **절은 세우지 않는다** — 절은 문서 본문에서만 열리고(회의록 §7-4
`Cell → (Block | CellHeading)*`), 표로 남는 표의 칸 안 제목은 태그를 지킨 채
절을 열지 않는 잎이다 (D-129).

## 순서

캡션·목록 묶음이 **제목 묶음보다 먼저**다. 제목이 뒤따르는 것을 쓸어 담으므로,
그림과 캡션이 먼저 한 덩어리가 되어야 절 안에서 쪼개지지 않는다. 상자 묶기는
캡션 짝짓기 **뒤**(㉠), 목록 묶기 **앞**이다 — 상자 안의 목록은 상자 안에서
묶는다.

## 불변식

`refined` 의 모든 노드가 트리에 **정확히 한 번** 나타난다. 묶음은 순서를 바꾸지
않는다 — 문서 순서가 보존되고 깊이만 생긴다.
"""

from __future__ import annotations

import collections
import dataclasses
import itertools
import re
from typing import Dict, List, Optional, Tuple, Union

from ..dla import refined

Member = Union[refined.Node, "Group"]

_PICTURE = ("figure", "chart")

# 절 계층을 세우지 않는 컨테이너. 명세 §2-4 — 평탄한 시퀀스로 둔다.
_PART_CONTAINERS = ("header", "footer", "footnotes", "endnotes", "comments")


@dataclasses.dataclass(frozen=True)
class Merge:
    """병합 원형 하나 — **원점 칸 하나 + 덮는 범위** (D-136).

    `origin` 은 원점 칸의 경로(`body[15].r45c1`)다. 덮는 자리는 행
    `rows`(IR₀ 행 번호 — 처음과 끝을 담는다) × 논리 열 `cols`(처음을 담고
    끝을 담지 않는다)다. 덮는 자리가 사각형이 아니면(위 행과 열 경계가
    다른 이어짐 칸) 같은 원점의 원형이 여럿이다.
    """

    origin: str
    rows: Tuple[int, int]
    cols: Tuple[int, int]


@dataclasses.dataclass(frozen=True)
class Layout:
    """표 묶음이 GFM 표로 낼 격자 — **병합 원형** (D-136 · 회의록 §7-5).

    병합은 문서 구조이고 값을 덮는 칸마다 되풀이하는 것은 ℓ 의 표현이다
    (D-123) — 그래서 원형은 **덮는 범위를 다 적는다.** 그림 칸 아래를
    비우는 것(D-39)과 전폭 행을 한 번만 내는 것(D-141)은 ℓ 이 정한다.

        lines   표로 내는 IR₀ 행 — 차례대로. 꺼내는 · 버리는 · 나누는
                행과 다른 조각의 행은 없다
        width   논리 열 수 — 그 행들이 실제로 쓴 격자 경계다 (D-39)
        merges  원점 + 덮는 범위. 덮는 칸이 없는 자리(`gridBefore` ·
                `gridAfter`)는 어느 원형에도 들지 않는다
    """

    lines: Tuple[int, ...] = ()
    width: int = 0
    merges: Tuple[Merge, ...] = ()


@dataclasses.dataclass(frozen=True)
class Group:
    """묶음 하나. `head` 는 앵커이고 담는 자리는 `members` 뿐이다."""

    kind: str                       # root | section | figure | table | list
                                    # | part | row | box_group | box
    head: str = ""
    level: int = 0
    detail: str = ""
    members: Tuple[Member, ...] = ()
    # 나뉜 표의 조각이 **담는 행** (D-130). 나누지 않은 표 묶음은 비운다 —
    # 표 하나가 묶음 하나이고 행은 R1 계획이 정한 그대로다
    rows: Tuple[int, ...] = ()
    # 표 묶음의 **병합 원형** (D-136). M 이 IR₀ 기하에서 싣는다
    # (`materialize._laid`) — 묶기만 하는 이 모듈은 비워 둔다
    layout: Optional[Layout] = None

    def walk(self):
        yield self
        for item in self.members:
            if isinstance(item, Group):
                yield from item.walk()

    def nodes(self):
        """잎 노드를 문서 순서로."""
        for item in self.members:
            if isinstance(item, Group):
                yield from item.nodes()
            else:
                yield item


_ROW = re.compile(r"\.r(\d+)c\d+")

# 본문 흐름의 부모. `body` 와 **본문 수준 `w:sdt` 사슬**이다 (D-56).
# `body[0]sdt` · `body[0]sdt[2]sdt` 가 맞고, 셀 컨테이너(`body[1].r0c0`)와
# 파트(`word/header1.xml`)는 안 맞는다.
_FLOW = re.compile(r"^body(\[\d+\]sdt)*$")


def _part_head(node: refined.Node) -> str:
    """담긴 파트의 경로 머리. 본문은 `body` 다.

        word/header1.xml            → word/header1.xml   (직속)
        word/header1.xml[0]sdt      → word/header1.xml   (`sdt` 안)
        word/header1.xml[0].r1c2    → word/header1.xml   (표 칸)
        body · body[0]sdt · body[5].r0c0  → body

    `container` 로 가르지 않는 이유: 표 칸 안 문단은 파트 안에 있어도
    `container` 가 `cell` 이다 (`dla/walk.py`). 경로에는 파트가 남아 있다.
    """
    return node.parent.split("[", 1)[0]


def _attr(node: refined.Node, name: str) -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return ""


_DEGEN = ("degenerate_row", "degenerate_col")


def _unwrapped(node: refined.Node) -> bool:
    """풀리는 표인가 (D-91 · D-145). **판단은 DLA 가 했다** — 표시만 읽는다.

        data                       표로 남는다
        degenerate_* · unwrap 0    표로 남는다 — 선·음영·머리가 있다
        degenerate_* · unwrap 1    푼다 — (가) 1×1 또는 (나) 정렬용
        grid · key_value           푼다 (정책 범위 밖)
    """
    if node.detail == "data":
        return False
    if node.detail in _DEGEN:
        return bool(_attr(node, "unwrap"))
    return True


def _opens(item: Member) -> bool:
    """절을 여는가. **글자 있는 `heading` 만** 연다 (D-132 · D-133)."""
    return (isinstance(item, refined.Node) and item.tag == "heading"
            and bool(item.text.strip()))


def _spread(members: List[Member]) -> List[Member]:
    """풀리는 표의 member 를 바깥 열에 펼칠 꼴로. 순서를 바꾸지 않는다.

    **절을 여는 제목을 담은 행은 행 묶음을 푼다** (D-145 ②). 행 묶음
    (D-18 · D-73)은 한 행을 한 줄로 낼 후보인데, 풀리는 표 안의 제목은
    본문 제목이라 절을 열어야 하고 행 한 줄 안에서는 절을 열 수 없다.
    그런 행의 블록은 묶지 않고 놓인 순서대로 둔다.
    """
    out: List[Member] = []
    for item in members:
        if isinstance(item, Group) and item.kind == "row" \
                and any(_opens(one) for one in item.members):
            out.extend(item.members)
        else:
            out.append(item)
    return out


def _marks(node: refined.Node, name: str) -> List[int]:
    return [int(x) for x in _attr(node, name).split(",") if x]


def _taken(node: refined.Node) -> Tuple[set, set]:
    """표 묶음 밖으로 나가는 **앞 토막 행 · 뒤 토막 행** (D-146).

    판단은 R1 계획이 했다 — `r1_cut`(꺼낸다) · `r1_drop`(버린다)은 둘 다
    가장자리 행이다. 꺼내는 행이 없으면 아무것도 나가지 않는다. 버리는 행은
    **꺼낸 행과 표 가장자리 사이**에 있을 때만 함께 나간다 — 표 묶음에 남기면
    꺼낸 행보다 뒤(앞 토막) · 앞(뒤 토막)에 놓여 잎 순서가 바뀐다.
    """
    cut = set(_marks(node, "r1_cut"))
    if not cut:
        return set(), set()
    edge = cut | set(_marks(node, "r1_drop"))
    lead = set()
    while len(lead) in edge:
        lead.add(len(lead))
    tail = edge - lead
    head = ({row for row in lead if row <= max(cut & lead)}
            if cut & lead else set())
    rear = ({row for row in tail if row >= min(cut & tail)}
            if cut & tail else set())
    return head, rear


def _row_of(table: str, path: str):
    """그 경로가 놓인 이 표의 행 번호. 이 표의 칸이 아니면 `None`."""
    found = (_ROW.match(path[len(table):])
             if path.startswith(table) else None)
    return int(found.group(1)) if found else None


def _row_at(table: str, item: Member):
    """그 member 가 놓인 행 번호 (`_row_of`)."""
    return _row_of(table, item.head if isinstance(item, Group) else item.path)


def _edge(node: refined.Node, members: List[Member]) -> List[Member]:
    """꺼내는 행의 member 를 행마다 `row` 묶음으로. 순서를 바꾸지 않는다.

    **노드가 하나뿐이고 그것이 절을 여는 제목인 꺼낸 행은 묶지 않는다** —
    본문 제목이므로 바깥 열에서 절을 연다 (D-146 · D-74). 문단이 여럿인 행은
    한 줄로 나가는 행이라 그 안의 제목은 절을 열지 않는다 (F-30). 버리는
    행은 늘 묶음이다 — 낼 글자가 없다. **나누는 행**(D-130)도 꺼낸 행과
    같은 꼴이다 — 조각 사이에서 표 밖이다.
    """
    cut = set(_marks(node, "r1_cut")) | set(_marks(node, "r1_split"))
    out: List[Member] = []
    for row in _rows_of(node.path, tuple(members)):
        if isinstance(row, Group) and row.kind == "row" \
                and _row_at(node.path, row.members[0]) in cut \
                and len(row.members) == 1 and _opens(row.members[0]):
            out.extend(row.members)
        else:
            out.append(row)
    return out


def _bands(node: refined.Node) -> List[List[int]]:
    """나누는 행(`r1_split`)을 **묶음**으로 — 연속한 행이 한 묶음이다 (D-130).

    두 묶음 사이에는 전폭이 아닌 행이 늘 있으므로 이어진 나누는 행은 한
    묶음이다.
    """
    out: List[List[int]] = []
    for row in sorted(_marks(node, "r1_split")):
        if out and out[-1][-1] + 1 == row:
            out[-1].append(row)
        else:
            out.append([row])
    return out


def _table_group(node: refined.Node, inner: List[Member]) -> List[Member]:
    """표로 남는 표 하나 — 표 묶음과 그 앞 · 뒤로 꺼낸 행 (D-146), 그리고
    나뉜 표면 조각마다 표 묶음 하나와 그 사이의 나누는 행 (D-130).

    `inner` 는 묶음에 담던 순서다 — 앞 캡션 · 표 노드 · 칸 · 뒤 캡션.
    꺼내는 행도 나누는 행도 없으면 지금처럼 묶음 하나다.
    """
    head, rear = _taken(node)
    bands = _bands(node)
    group = dict(kind="table", head=node.path, detail=node.detail)
    if not head and not rear and not bands:
        return [Group(members=tuple(inner), **group)]
    at = inner.index(node)
    lead: List[Member] = []
    kept: List[List[Member]] = [[] for _ in range(len(bands) + 1)]
    gaps: List[List[Member]] = [[] for _ in bands]
    tail: List[Member] = []
    caps: List[Member] = []          # 뒤 캡션 — 이 표의 칸이 아니다
    for item in inner[at + 1:]:
        row = _row_at(node.path, item)
        if row is None:
            caps.append(item)
        elif row in head:
            lead.append(item)
        elif row in rear:
            tail.append(item)
        else:
            # 앞에서 끝난 묶음의 수가 곧 조각 번호다. 나누는 행이면 그 수가
            # 자기 묶음의 번호다
            place = sum(1 for band in bands if band[-1] < row)
            (gaps if any(row in band for band in bands)
             else kept)[place].append(item)
    out: List[Member] = []
    if lead:
        # **앞 토막을 꺼내면 표 노드와 앞 캡션도 묶음 밖이다** — 꺼낸 행보다
        # 앞에 놓여야 잎 순서가 그대로다 (I1′ (c))
        out.extend(inner[:at + 1])
        out.extend(_edge(node, lead))
    else:
        kept[0] = list(inner[:at + 1]) + kept[0]
    if not tail:
        kept[-1] = kept[-1] + caps
    if not bands:
        out.append(Group(members=tuple(kept[0]), **group))
    else:
        total = int(_attr(node, "r1_rows") or 0)
        for place, members in enumerate(kept):
            # **조각은 담는 행을 밝힌다** — 나누는 묶음 사이의 행 가운데 표
            # 묶음 밖으로 꺼내지 않은 것 전부다. 잎이 없는 행도 든다
            low = bands[place - 1][-1] + 1 if place else 0
            high = bands[place][0] if place < len(bands) else total
            rows = tuple(row for row in range(low, high)
                         if row not in head and row not in rear)
            out.append(Group(members=tuple(members), rows=rows, **group))
            if place < len(bands):
                out.extend(_edge(node, gaps[place]))
    if tail:
        # 뒤 캡션은 꺼낸 꼬리 행 뒤다 — 잎 순서
        out.extend(_edge(node, tail))
        out.extend(caps)
    return out


def _rows_of(table: str, members: Tuple[Member, ...]) -> List[Member]:
    """셀 members 를 **`w:tr` 단위 묶음**으로 모은다 (D-18).

    `row_join` 이 실린 표에서만 부른다. 행은 `w:tr` 로 IR₀ 에 **있는** 요소
    이므로 합성 노드가 아니고, 묶음은 **순서를 바꾸지 않는다** — 깊이만 생긴다.

    행을 알 수 없는 member(경로가 이 표의 격자 모양이 아닌 것)는 **그대로
    둔다.** 묶지 못한 것을 버리면 노드가 사라지고 잎 불변식이 깨진다.
    """
    out: List[Member] = []
    for item in members:
        path = item.head if isinstance(item, Group) else item.path
        found = (_ROW.match(path[len(table):])
                 if path.startswith(table) else None)
        if found is None:
            out.append(item)
            continue
        here = "%s.r%s" % (table, found.group(1))
        if out and isinstance(out[-1], Group) and out[-1].kind == "row" \
                and out[-1].head == here:
            out[-1] = dataclasses.replace(
                out[-1], members=out[-1].members + (item,))
        else:
            out.append(Group(kind="row", head=here, members=(item,)))
    return out


def _pair(seq: List[Member], cells: Dict[str, Tuple[Member, ...]]) -> List[Member]:
    """표·그림·차트를 묶는다.

    **표로 남는 표는 캡션이 없어도 묶음이 된다** — 셀 내용을 담을 자리가
    필요하기 때문이다. 풀리는 표는 묶지 않고 펼친다 (D-145 · `_spread`).
    그림·차트는 캡션이 있을 때만 묶는다 (담을 것이 없으면 묶음이 빈
    껍데기다).

    **대상이 이 시퀀스 안에 있을 때만 묶는다.** 밖을 가리키는 캡션은 제자리에
    둔다 — 다른 컨테이너로 옮기는 것은 구조 변경이고, 묶음은 순서를 바꾸지
    않는다.

    이 조건이 없으면 **캡션이 통째로 사라진다.** 실측: D7b 가 격자의 같은 열
    위 셀까지 보게 되자 `body[44].r1c0[0]` 의 대상이 다른 셀의
    `body[44].r0c0[0]` 이 됐다. 캡션은 "짝지은 쪽에서 담는다" 며 자기
    시퀀스에서 빠지는데, 대상 쪽 시퀀스는 그 캡션을 모르므로 아무도 담지
    않는다. I1·I2·I4 가 동시에 잡았다.
    """
    here = {item.path for item in seq if isinstance(item, refined.Node)}
    partner: Dict[str, str] = {}
    for item in seq:
        if isinstance(item, refined.Node) and item.tag == "caption" \
                and item.target in here:
            partner[item.target] = item.path
    paired = set(partner.values())

    out: List[Member] = []
    for item in seq:
        if isinstance(item, Group):
            out.append(item)
            continue
        if item.tag == "caption" and item.path in paired:
            continue                       # 짝지은 쪽에서 담는다
        mate = partner.get(item.path)
        inner: List[Member] = [item]
        # **셀을 먼저 붙인다.** 뒤에 붙이면 표 아래에 있던 캡션이 셀보다
        # 앞으로 끼어들어 읽기 순서가 뒤집힌다 — 실측으로 겪었고
        # [I1](../../02_docs/spec/invariants.md#i1)이 트리를 보게 된 뒤에야
        # 잡혔다 (`L1_spec02 body[24]` · `L2_complex` · `L2_math`, 3 문서).
        # 글자 수가 같아서 개수 비교로는 보이지 않는다.
        if item.tag == "table":
            got = tuple(cells.get(item.path, ()))
            # **`key_value` 는 행을 묶는다** (D-18). 표시는 Materialize 가
            # 실었고(`row_join`), 여기서는 그 표시만 읽는다 — DLA 의 라벨
            # 어휘를 다시 읽지 않는다 (경계 원칙 D-05)
            inner.extend(_rows_of(item.path, got)
                         if _attr(item, "row_join") else got)
        if mate:
            found = next((n for n in seq if isinstance(n, refined.Node)
                          and n.path == mate), None)
            if found is not None:
                # 캡션이 앞에 있었으면 앞에, 뒤에 있었으면 뒤에 — 문서 순서다.
                # 표 위로 올리는 것은 **정규화 소관**이지 묶음의 일이 아니다.
                if seq.index(found) < seq.index(item):
                    inner.insert(0, found)
                else:
                    inner.append(found)
        if item.tag == "table" and _unwrapped(item):
            # **풀리는 표는 표 묶음이 아니다** (D-145) — 캡션 · 표 노드(자리
            # 표시 잎) · 칸의 내용을 묶음에 담던 순서 그대로 바깥 열에 둔다
            out.extend(_spread(inner))
        elif item.tag == "table":
            # 꺼내는 가장자리 행은 표 묶음 앞 · 뒤에 둔다 (D-146)
            out.extend(_table_group(item, inner))
        elif item.tag in _PICTURE and mate:
            out.append(Group(kind="figure", head=item.path,
                             detail=item.tag, members=tuple(inner)))
        else:
            out.extend(inner)
    return out


def _attr(node: refined.Node, name: str, fallback: str = "") -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return fallback


def _depths(items: List[refined.Node]) -> List[int]:
    """항목마다 중첩 깊이 (D-142). `ilvl` 을 그대로 쓰지 않는다.

        부모   앞에 나온 항목 가운데 `ilvl` 이 더 작은 가장 가까운 것
        깊이   부모의 깊이 + 1 · 부모가 없으면 0 (목록의 맨 위)

    그래서 깊이는 앞 항목보다 **최대 한 단계**만 깊어지고, 항목 없는 겉
    목록이 생기지 않는다. **빈 부모 항목을 지어내지 않는다** — 문서에 없는
    구조다. 부모 없는 깊은 항목이 여럿 이어지면 **서로 형제다** — 첫째의
    자식으로 만들면 그것도 문서에 없는 구조다. 번호 글자는 `DN` 이 `ilvl`
    로 정했고 여기서 바꾸지 않는다 — 깎는 것은 트리의 중첩뿐이다.

    `chain` 은 부모가 될 수 있는 항목의 `(ilvl, 깊이)` 이고 `ilvl` 이
    오름차순이다. 새 항목보다 `ilvl` 이 작지 않은 것을 걷어 내면 끝에 남은
    것이 가장 가까운 부모다.
    """
    out: List[int] = []
    chain: List[Tuple[int, int]] = []
    for item in items:
        ilvl = int(_attr(item, "lvl", "0") or 0)
        while chain and chain[-1][0] >= ilvl:
            chain.pop()
        depth = chain[-1][1] + 1 if chain else 0
        chain.append((ilvl, depth))
        out.append(depth)
    return out


def _nest_list(items: List[refined.Node]) -> Group:
    """한 목록을 **깊이**(`_depths`)로 중첩한다. 스택 하나다.

    **깊이가 깊어지면 마지막 항목 아래로 들어간다.** 얕아지면 그 깊이까지
    닫는다. 실측: `L2_complex` 의 `numId=3` 이 `lvl 0→1→2→0→1` 로 3 단이다.

    깊이는 0 에서 시작하고 한 번에 한 단계만 깊어지므로 스택의 수준은 늘
    `0, 1, …` 로 이어진다 — 바닥의 묶음 하나가 목록 전체다.
    """
    root: List[Member] = []
    stack: List[Tuple[int, List[Member], refined.Node]] = []

    def close(level: int) -> None:
        while stack and stack[-1][0] >= level:
            got, members, head = stack.pop()
            group = Group(kind="list", head=head.path, level=got,
                          detail=head.detail, members=tuple(members))
            (stack[-1][1] if stack else root).append(group)

    for item, level in zip(items, _depths(items)):
        if not stack:
            stack.append((level, [item], item))
            continue
        if level > stack[-1][0]:
            stack.append((level, [item], item))
        else:
            close(level + 1)
            if stack and stack[-1][0] == level:
                stack[-1][1].append(item)
            else:
                stack.append((level, [item], item))
    close(0)
    return root[0]


# 칸 · 행 경계. 경로를 그 앞에서 자르면 그것을 담은 바깥 블록의 경로다
_CUT = re.compile(r"\.r\d+")


def _box_of(node: refined.Node) -> Tuple[str, ...]:
    """그 잎이 든 상자 — `(닻 문단 경로, 상자 번호)`, 아니면 빈 값 (D-138).

    **M 이 옮긴 잎은 상자 밖이다** (㉡). M4 가 꺼낸 중첩 표는 `parent` 가
    바깥 표의 컨테이너로 바뀌어 닻과 같은 컨테이너에 있지 않다.
    """
    if not node.box or node.box[0].rsplit("[", 1)[0] != node.parent:
        return ()
    return node.box


def _top(path: str, tops: Dict[str, Tuple[str, ...]]) -> str:
    """그 경로를 담은 **이 열의 상자 블록**. 없으면 빈 값.

    member 는 열의 블록 자신(잎 · 짝지은 묶음의 머리)이거나 그 자손(풀린 표가
    펼친 칸 내용 · 꺼낸 행)이다. 자손의 경로는 블록의 경로 뒤에 `.rN…` 이
    붙는다.
    """
    if path in tops:
        return path
    for found in _CUT.finditer(path):
        if path[:found.start()] in tops:
            return path[:found.start()]
    return ""


def _boxes(seq: List[Member], raw) -> List[Member]:
    """닻 문단 하나에 붙은 상자 블록을 **상자 묶음** 하나로 (D-138).

    `raw` 는 짝짓기 전의 열이다 — 상자 블록은 그 열의 잎이다. `seq` 는 짝지은
    뒤의 열이고, member 는 머리(짝지은 묶음 · 풀린 표의 자손이면 그 표)가 든
    상자를 따른다 (㉠). 같은 닻의 상자 블록은 닻 뒤에 이어서 놓이므로 이어진
    member 를 묶는다 — **순서를 바꾸지 않는다.** 상자 안의 목록은 상자 안에서
    묶는다.
    """
    tops = {node.path: _box_of(node) for node in raw if _box_of(node)}
    if not tops:
        return seq
    out: List[Member] = []
    for item in seq:
        here = item.head if isinstance(item, Group) else item.path
        box = tops.get(_top(here, tops), ())
        if not box:
            out.append(item)
            continue
        last = out[-1] if out else None
        if isinstance(last, Group) and last.kind == "box_group" \
                and last.head == box[0]:
            shelf = list(last.members)
            if shelf[-1].detail == box[1]:
                shelf[-1] = dataclasses.replace(
                    shelf[-1], members=shelf[-1].members + (item,))
            else:
                shelf.append(Group(kind="box", head=here, detail=box[1],
                                   members=(item,)))
            out[-1] = dataclasses.replace(last, members=tuple(shelf))
        else:
            out.append(Group(kind="box_group", head=box[0], members=(
                Group(kind="box", head=here, detail=box[1],
                      members=(item,)),)))
    return [dataclasses.replace(item, members=tuple(
                dataclasses.replace(box, members=tuple(_runs(list(
                    box.members)))) for box in item.members))
            if isinstance(item, Group) and item.kind == "box_group" else item
            for item in out]


def _runs(seq: List[Member]) -> List[Member]:
    """연속한 목록 항목을 묶는다. **`numId` 가 경계다.**

    `numId` 가 바뀌면 다른 목록이다. 같으면 `ilvl` 이 달라도 같은 목록 안의
    **중첩**이다 — 갈래(bullet/ordered)로만 가르면 둘 다 잃는다. 실측:
    `L1_naive` 는 `numId` 2·3·4·5 가 이어져 네 목록이고, `L2_complex` 는
    `numId=3` 하나가 3 단 중첩이다.
    """
    out: List[Member] = []
    run: List[refined.Node] = []

    def flush():
        if run:
            out.append(_nest_list(list(run)))
            run.clear()

    for item in seq:
        if isinstance(item, refined.Node) and item.tag == "list_item":
            if run and _attr(run[0], "num_id") != _attr(item, "num_id"):
                flush()
            run.append(item)
            continue
        flush()
        out.append(item)
    flush()
    return out


def _nest(seq: List[Member]) -> Tuple[Member, ...]:
    """제목으로 절을 세운다. 수준이 같거나 얕은 제목에서 닫힌다.

    **글자가 없는 제목은 절을 열지 않는다** (D-132) — 다른 블록과 같은 잎으로
    둔다. 열지 않으므로 닫지도 않는다. 문서 제목(`title`)도 잎이다 — 절을
    여는 것은 `heading` 뿐이다 (D-133 · 회의록 §7-4 `Doc → Title? Block*
    Section*`). 칸 안에서는 부르지 않는다 (D-129).
    """
    root: List[Member] = []
    stack: List[Tuple[int, List[Member], str]] = []

    def close(level: int) -> None:
        while stack and stack[-1][0] >= level:
            got, members, head = stack.pop()
            group = Group(kind="section", head=head, level=got,
                          members=tuple(members))
            (stack[-1][1] if stack else root).append(group)

    for item in seq:
        if _opens(item):
            try:
                level = int(item.detail or 0)
            except ValueError:
                level = 0
            close(level)
            stack.append((level, [item], item.path))
            continue
        (stack[-1][1] if stack else root).append(item)
    close(0)
    return tuple(root)


def build(nodes: Tuple[refined.Node, ...]) -> Group:
    """정제된 태그 열을 논리 트리로. 깊은 컨테이너부터 묶어 올라온다."""
    by_parent: Dict[str, List[refined.Node]] = collections.defaultdict(list)
    for node in nodes:
        by_parent[node.parent].append(node)

    # 셀 컨테이너(`body[1].r0c0`)를 먼저 묶고, 그 결과를 표 경로로 모은다.
    # 깊은 것부터 돌아야 중첩 표의 셀이 한 번에 올라온다.
    cells: Dict[str, List[Member]] = collections.defaultdict(list)
    for parent in sorted(by_parent, key=lambda p: -p.count(".r")):
        if not parent.count(".r"):
            continue
        raw = list(by_parent[parent])
        seq = _pair(raw, cells)
        seq = _boxes(seq, raw)
        seq = _runs(seq)
        # **마지막** `.r` 에서 끊는다. 첫 `.r` 에서 끊으면
        # `body[75].r1c1[1].r0c0` 의 소유자가 안쪽 표가 아니라 바깥 표
        # `body[75]` 가 되어, 중첩 표의 셀이 바깥 표의 셀 앞으로 올라간다 —
        # 실측 `L2_complex body[75]`, I1 이 트리를 보게 된 뒤에 잡혔다.
        owner = parent.rsplit(".r", 1)[0]
        # **칸 안에서는 절을 세우지 않는다** (D-129) — 절은 문서 본문에서만
        # 열린다. 풀리는 표의 칸(D-145)과 꺼내는 행의 칸(D-146)은 내용이 표
        # 밖에 놓이므로 그 안의 제목이 바깥 열에서 절을 연다. 표로 남는 표의
        # 칸 안 제목은 절을 열지 않는 잎(`CellHeading`)이다 — 태그는 그대로다
        cells[owner].extend(seq)

    # **`w:sdt` 는 본문 흐름의 투명한 포장이다** (D-56 · F-29). 그 안의
    # 블록은 `container` 가 `body` 인데 `parent` 가 `body[0]sdt` 다. 전에는
    # `by_parent["body"]` 하나만 거둬 **그 블록이 트리에서 사라졌다** —
    # 외부 7문서 · 167노드 · 출력 2,137자.
    #
    # `by_parent` 의 바구니를 이어 붙이지 않고 `nodes` 를 순서대로 거른다.
    # 두 바구니를 이으면 `sdt` 안과 바깥이 섞인 문서에서 **문서 순서가
    # 깨진다.**
    flow = [node for node in nodes if _FLOW.match(node.parent)]
    body = _nest(_runs(_boxes(_pair(flow, cells), flow)))

    # 파트 종류는 **파트 머리당 하나**다. 표 칸 안 문단은 `container` 가
    # `cell` 이라 그 묶음만으로는 종류를 알 수 없으므로 같은 파트의 다른
    # 노드에서 가져온다 (표만 든 파트는 알 수 없고 `cell` 로 남는다).
    kind_of: Dict[str, str] = {}
    for node in nodes:
        if node.container in _PART_CONTAINERS:
            kind_of.setdefault(_part_head(node), node.container)

    # **파트는 평탄한 시퀀스로 둔다** (명세 §2-4). 절 계층이 없는 자리이고,
    # 트리에서 빼면 노드를 잃는다 — 실측으로 겪었고 잎 불변식이 잡았다.
    #
    # **경로 머리로 모은다** (F-37 · F-14). 전에는 `node.parent` 가 같은
    # 노드만 담았고 `container in _PART_CONTAINERS` 로 걸렀다. 파트 표
    # 칸 문단의 `parent` 는 `word/header1.xml[0].r1c2` 이고 `container` 는
    # `cell` 이므로(`dla/walk.py`) **양쪽에서 빠졌다** — 전수 458노드 ·
    # 6,843자 · 16문서.
    #
    # **이어진 구간으로 끊는다.** 묶음은 순서를 바꾸지 않아야 하므로
    # (I1′ (c)) 입력 열을 머리가 바뀌는 자리에서만 자른다 — 자른 조각을
    # 이어 붙이면 입력 열 그대로다. 한 파트의 노드가 최종 열에서 떨어져
    # 있으면 그 파트의 묶음이 **둘**이 된다. 그것이 지금의 모양이다:
    # `refined._sort_key` 가 파트 표 칸을 `rank 99` 로 두어 모든 파트
    # **뒤**로 보낸다.
    parts: List[Member] = []
    for head, items in itertools.groupby(nodes, key=_part_head):
        if head in ("", "body"):
            continue
        members = tuple(items)
        parts.append(Group(kind="part", head=head,
                           detail=kind_of.get(head, members[0].container),
                           members=members))
    return Group(kind="root", members=body + tuple(parts))
