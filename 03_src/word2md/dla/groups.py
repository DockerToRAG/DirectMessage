# -*- coding: utf-8 -*-
"""DG — 태그를 규칙으로 **재귀 묶는다.** 이것이 DLA 의 본체다.

태그 붙이기는 재료다 (`blocks.py`·`headings.py`·`captions.py`·`tables.py`).
이 패스는 그 태그 열을 **중첩 영역**으로 묶는다 — 그 결과가 IR₁ 이다.

## 묶음 규칙 — 전부 위치와 태그만 본다

    그림·차트 + 인접 캡션          →  figure 그룹
    표 + 인접 캡션                →  table 그룹
    연속한 같은 numId 목록 항목     →  list 그룹
    제목(수준 n) + 뒤따르는 것      →  section 그룹 (수준 n 이하 제목에서 닫힘)

글자를 읽지 않고 임계값도 없다. 근거는 **태그와 인접성** 뿐이다.

## 재귀가 두 방향으로 일어난다

**세로** — section 안에 section 이 들어간다 (수준 비교).
**가로** — 표의 셀 안에도 같은 묶음을 돌린다. 셀은 블록을 담으므로 그 안에서도
그림+캡션, 목록, 제목이 나올 수 있다. 실측: 선언된 캡션 20 개 중 5 개가 셀
안이다.

## 순서

캡션 묶음이 **제목 묶음보다 먼저**다. 제목 묶음이 "뒤따르는 것" 을 쓸어 담으므로,
그림과 캡션이 먼저 한 덩어리가 되어야 절 안에서 둘이 쪼개지지 않는다.

목록 묶음도 제목보다 먼저다 — 같은 이유다.

## 불변식

잎 노드(경로)가 트리에 **정확히 한 번** 나타난다. 묶음은 순서를 바꾸지 않는다 —
문서 순서가 그대로 보존되고, 깊이만 생긴다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional, Tuple, Union

from .. import ir0
from . import blocks as _blocks
from . import captions as _captions
from . import headings as _headings
from . import tables as _tables
from .walk import Site, TableSite

_INDEX = re.compile(r"^(.*)\[(\d+)\]$")

Member = Union[str, "Group"]


@dataclasses.dataclass(frozen=True)
class Group:
    """묶음 하나. 잎은 경로 문자열이고 가지는 다시 `Group` 이다."""

    kind: str                       # root | section | figure | table | list
    # 묶음을 여는 노드의 경로. **앵커일 뿐이고 담는 자리가 아니다** — 그 경로도
    # `members` 에 한 번 들어간다. 양쪽에 두면 잎이 두 번 세어진다.
    head: str = ""
    level: int = 0                  # section 만 씀
    detail: str = ""                # list 의 bullet/ordered, figure 의 chart 등
    members: Tuple[Member, ...] = ()

    def walk(self):
        yield self
        for item in self.members:
            if isinstance(item, Group):
                yield from item.walk()

    def leaves(self):
        """잎 경로를 문서 순서로. `head` 는 `members` 에 이미 있으므로 세지 않는다."""
        for item in self.members:
            if isinstance(item, Group):
                yield from item.leaves()
            else:
                yield item


@dataclasses.dataclass(frozen=True)
class Tagged:
    """한 자리의 태그. 여러 패스의 라벨을 한 모양으로 모은다."""

    path: str
    kind: str                       # heading | caption | table | 그 밖은 DB
    level: int = 0
    detail: str = ""
    target: str = ""                # caption 이 가리키는 곳
    num_id: str = ""                # list 묶음용


def collect(sites: Tuple[Site, ...], tsites: Tuple[TableSite, ...],
            headings: Tuple[_headings.Label, ...],
            captions: Tuple[_captions.CaptionLabel, ...],
            tables: Tuple[_tables.TableLabel, ...],
            labels: Tuple[_blocks.BlockLabel, ...]) -> Dict[str, Tagged]:
    """경로 → 태그. 문단과 표를 한 사전에 모은다."""
    out: Dict[str, Tagged] = {}
    for item in labels:
        num = ""
        site = None
        out[item.path] = Tagged(path=item.path, kind=item.kind,
                                detail=item.detail)
    for site in sites:
        got = out.get(site.path)
        if got is not None and got.kind == "list":
            num = site.para.numbering.num_id if site.para.numbering else ""
            out[site.path] = dataclasses.replace(got, num_id=num)
    for item in headings:
        out[item.path] = Tagged(path=item.path, kind="heading",
                                level=item.level)
    for item in captions:
        out[item.path] = Tagged(path=item.path, kind="caption",
                                detail=item.kind, target=item.target)
    for item in tables:
        out[item.path] = Tagged(path=item.path, kind="table",
                                detail=item.kind)
    return out


def _order(container: str, tags: Dict[str, Tagged]) -> List[str]:
    """한 컨테이너의 자리들을 색인 순서로. `body` 또는 `body[7].r0c1`."""
    found = []
    for path in tags:
        match = _INDEX.match(path)
        if match and match.group(1) == container:
            found.append((int(match.group(2)), path))
    return [p for _, p in sorted(found)]


def _pair_captions(seq: List[Member], tags) -> List[Member]:
    """그림·차트·표를 인접 캡션과 묶는다. 캡션의 `target` 을 근거로 쓴다."""
    out: List[Member] = []
    used = set()
    for index, item in enumerate(seq):
        if not isinstance(item, str) or item in used:
            continue
        tag = tags.get(item)
        if tag is None or tag.kind not in ("figure", "chart", "table"):
            continue
        mate = ""
        for other in seq:
            if not isinstance(other, str) or other in used:
                continue
            got = tags.get(other)
            if got is not None and got.kind == "caption" and got.target == item:
                mate = other
                break
        if mate:
            used.add(item)
            used.add(mate)
    result: List[Member] = []
    done = set()
    for item in seq:
        if not isinstance(item, str) or item not in used or item in done:
            if not (isinstance(item, str) and item in done):
                result.append(item)
            continue
        tag = tags[item]
        if tag.kind == "caption":
            continue                      # 짝지은 쪽에서 담는다
        mate = next((o for o in seq if isinstance(o, str)
                     and tags.get(o) is not None
                     and tags[o].kind == "caption"
                     and tags[o].target == item), "")
        done.add(item)
        done.add(mate)
        kind = "table" if tag.kind == "table" else "figure"
        members = ([mate, item] if seq.index(mate) < seq.index(item)
                   else [item, mate])
        result.append(Group(kind=kind, head=item, detail=tag.detail,
                            members=tuple(members)))
    return result


def _pair_lists(seq: List[Member], tags) -> List[Member]:
    """연속한 같은 `numId` 목록 항목을 한 묶음으로."""
    out: List[Member] = []
    run: List[str] = []
    num = ""

    def flush():
        if not run:
            return
        if len(run) == 1 and False:
            out.append(run[0])
        else:
            out.append(Group(kind="list", head=run[0],
                             detail=tags[run[0]].detail,
                             members=tuple(run)))
        run.clear()

    for item in seq:
        tag = tags.get(item) if isinstance(item, str) else None
        if tag is not None and tag.kind == "list":
            if run and tag.num_id != num:
                flush()
            num = tag.num_id
            run.append(item)
            continue
        flush()
        out.append(item)
    flush()
    return out


def _nest_sections(seq: List[Member], tags) -> List[Member]:
    """제목으로 절을 세운다. 수준이 같거나 얕은 제목에서 닫힌다."""
    root: List[Member] = []
    stack: List[Tuple[int, List[Member], str]] = []

    def put(item: Member) -> None:
        (stack[-1][1] if stack else root).append(item)

    def close(level: int) -> None:
        while stack and stack[-1][0] >= level:
            got_level, members, head = stack.pop()
            group = Group(kind="section", head=head, level=got_level,
                          members=tuple(members))
            (stack[-1][1] if stack else root).append(group)

    for item in seq:
        tag = tags.get(item) if isinstance(item, str) else None
        if tag is not None and tag.kind == "heading":
            close(tag.level)
            stack.append((tag.level, [item], item))
            continue
        put(item)
    close(0)
    return root


def _group(container: str, tags, cells) -> Tuple[Member, ...]:
    """한 컨테이너를 묶는다. 셀이 있으면 그 안으로 재귀한다."""
    seq: List[Member] = []
    for path in _order(container, tags):
        inner = cells.get(path)
        if inner:
            members = tuple(x for child in inner
                            for x in _group(child, tags, cells))
            seq.append(Group(kind="table", head=path,
                             detail=tags[path].detail,
                             members=(path,) + members))
        else:
            seq.append(path)
    seq = _pair_captions(seq, tags)
    seq = _pair_lists(seq, tags)
    return tuple(_nest_sections(seq, tags))


def build(sites, tsites, headings, captions, tables, labels) -> Group:
    """IR₁ — 태그를 재귀 묶은 트리."""
    tags = collect(sites, tsites, headings, captions, tables, labels)
    cells: Dict[str, List[str]] = {}
    for site in tsites:
        inner = []
        for r, row in enumerate(site.table.rows):
            for c, _cell in enumerate(row.cells):
                inner.append("%s.r%dc%d" % (site.path, r, c))
        cells[site.path] = inner
    return Group(kind="root", members=_group("body", tags, cells))
