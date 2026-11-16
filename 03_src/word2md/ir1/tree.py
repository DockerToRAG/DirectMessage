# -*- coding: utf-8 -*-
"""태그 열을 **재귀 묶어** 논리 트리를 만든다.

입력은 `dla.refined.build` 가 낸 평면 열이다 — 문서 순서이고 노드마다 태그가
하나다. 그래서 이 모듈은 조인을 하지 않고 **묶기만** 한다.

## 규칙 — 태그와 인접성만 본다

    그림·차트·표 + 인접 캡션      →  figure | table 묶음
    연속한 같은 갈래 목록 항목      →  list 묶음
    제목(수준 n) + 뒤따르는 것     →  section 묶음 (수준 n 이하 제목에서 닫힘)

글자를 읽지 않고 임계값도 없다.

## 재귀가 두 방향이다

**세로** — section 안에 section 이 들어간다 (수준 비교).
**가로** — 표의 셀 안에서 같은 묶음을 다시 돈다. 노드의 `parent` 가 컨테이너
경로이므로 컨테이너별로 나눠 돌리면 된다. 실측: 선언된 캡션 20 개 중 5 개가
셀 안이다.

## 순서

캡션·목록 묶음이 **제목 묶음보다 먼저**다. 제목이 뒤따르는 것을 쓸어 담으므로,
그림과 캡션이 먼저 한 덩어리가 되어야 절 안에서 쪼개지지 않는다.

## 불변식

`refined` 의 모든 노드가 트리에 **정확히 한 번** 나타난다. 묶음은 순서를 바꾸지
않는다 — 문서 순서가 보존되고 깊이만 생긴다.
"""

from __future__ import annotations

import collections
import dataclasses
from typing import Dict, List, Tuple, Union

from ..dla import refined

Member = Union[refined.Node, "Group"]

_PICTURE = ("figure", "chart")


@dataclasses.dataclass(frozen=True)
class Group:
    """묶음 하나. `head` 는 앵커이고 담는 자리는 `members` 뿐이다."""

    kind: str                       # root | section | figure | table | list
    head: str = ""
    level: int = 0
    detail: str = ""
    members: Tuple[Member, ...] = ()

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


def _pair(seq: List[Member], cells: Dict[str, Tuple[Member, ...]]) -> List[Member]:
    """표·그림·차트를 묶는다.

    **표는 캡션이 없어도 묶음이 된다** — 셀 내용을 담을 자리가 필요하기
    때문이다. 그림·차트는 캡션이 있을 때만 묶는다 (담을 것이 없으면 묶음이
    빈 껍데기다).
    """
    partner: Dict[str, str] = {}
    for item in seq:
        if isinstance(item, refined.Node) and item.tag == "caption" \
                and item.target:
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
        if mate:
            found = next((n for n in seq if isinstance(n, refined.Node)
                          and n.path == mate), None)
            if found is not None:
                # 캡션이 앞에 있었으면 앞에 둔다 — 문서 순서를 지킨다
                if seq.index(found) < seq.index(item):
                    inner.insert(0, found)
                else:
                    inner.append(found)
        if item.tag == "table":
            inner.extend(cells.get(item.path, ()))
            out.append(Group(kind="table", head=item.path,
                             detail=item.detail, members=tuple(inner)))
        elif item.tag in _PICTURE and mate:
            out.append(Group(kind="figure", head=item.path,
                             detail=item.tag, members=tuple(inner)))
        else:
            out.extend(inner)
    return out


def _runs(seq: List[Member]) -> List[Member]:
    """연속한 같은 갈래 목록 항목을 묶는다."""
    out: List[Member] = []
    run: List[refined.Node] = []

    def flush():
        if run:
            out.append(Group(kind="list", head=run[0].path,
                             detail=run[0].detail, members=tuple(run)))
            run.clear()

    for item in seq:
        if isinstance(item, refined.Node) and item.tag == "list":
            if run and run[0].detail != item.detail:
                flush()
            run.append(item)
            continue
        flush()
        out.append(item)
    flush()
    return out


def _nest(seq: List[Member]) -> Tuple[Member, ...]:
    """제목으로 절을 세운다. 수준이 같거나 얕은 제목에서 닫힌다."""
    root: List[Member] = []
    stack: List[Tuple[int, List[Member], str]] = []

    def close(level: int) -> None:
        while stack and stack[-1][0] >= level:
            got, members, head = stack.pop()
            group = Group(kind="section", head=head, level=got,
                          members=tuple(members))
            (stack[-1][1] if stack else root).append(group)

    for item in seq:
        if isinstance(item, refined.Node) and item.tag == "heading":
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
        seq = _pair(list(by_parent[parent]), cells)
        seq = _runs(seq)
        owner = parent.split(".r")[0]
        cells[owner].extend(_nest(seq))

    seq = _pair(list(by_parent.get("body", [])), cells)
    seq = _runs(seq)
    return Group(kind="root", members=_nest(seq))
