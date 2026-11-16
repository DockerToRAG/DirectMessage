# -*- coding: utf-8 -*-
"""정제된 IR₀ — **IR₁ 파서가 바로 걸을 수 있는 하나의 태그 열.**

DLA 의 산출물이 라벨 목록 여러 개로 흩어져 있으면, IR₁ 파서가 경로로 조인해서
태그를 모아야 한다. 그 조인은 파서의 일이 아니다. 이 모듈이 그것을 한 번만
하고, **문서 순서의 평면 열** 하나를 낸다.

묶지 않는다. 트리를 만들지 않는다. 그것이 IR₁ 파서의 일이다.

## 한 노드가 담는 것

    path      어느 자리인가 — 문서 순서를 유도하는 키
    tag       무엇인가 — 태그 하나
    detail    태그 안의 갈래 (제목 수준, 목록 bullet/ordered, 수식 display/inline)
    depth     컨테이너 깊이 (본문 0, 셀 안 1, 중첩 셀 2 …)
    parent    담은 컨테이너의 경로. 본문은 빈 문자열
    text      원문 글자 (판정이 아니다)
    target    캡션이 가리키는 곳. 캡션만
    evidence  어느 선언에서 왔는가

## 태그 하나 원칙

한 자리에 태그가 둘이면 IR₁ 파서가 어느 것으로 파싱할지 모른다. 그래서 이
모듈이 **우선순위를 한곳에서 정한다**:

    heading  >  caption  >  table  >  (DB 의 블록 태그)

앞의 셋은 역할 선언에서 오고 DB 는 구성에서 온다. 역할이 더 구체적이다.

## 불변식

IR₀ 의 모든 문단과 표가 열에 **정확히 한 번** 나타난다. 빠지면 IR₁ 이 그
노드를 못 보고, 겹치면 두 번 파싱된다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, Tuple

from . import blocks as _blocks
from . import captions as _captions
from . import headings as _headings
from . import tables as _tables
from .walk import Site, TableSite

# `body[7].r0c1[2]` → 컨테이너 `body[7].r0c1`, 색인 2
_SPLIT = re.compile(r"^(.*)\[(\d+)\]$")


@dataclasses.dataclass(frozen=True)
class Node:
    """정제된 노드 하나. 태그가 정확히 하나다."""

    path: str
    tag: str
    detail: str = ""
    depth: int = 0
    parent: str = ""
    text: str = ""
    target: str = ""
    evidence: str = ""


def _place(path: str) -> Tuple[str, int]:
    found = _SPLIT.match(path)
    if not found:
        return "", 0
    return found.group(1), int(found.group(2))


def _depth(container: str) -> int:
    """컨테이너 깊이. `body` 0, `body[7].r0c1` 1, 중첩 셀 2 …"""
    return container.count(".r")


def _sort_key(path: str):
    """문서 순서. 경로의 숫자를 순서대로 뽑아 비교한다.

    문자열로 정렬하면 `body[10]` 이 `body[2]` 보다 앞에 온다. 숫자 열로
    비교해야 문서 순서가 된다.
    """
    return tuple(int(x) for x in re.findall(r"\d+", path))


def build(sites: Tuple[Site, ...], tsites: Tuple[TableSite, ...],
          headings: Tuple[_headings.Label, ...],
          captions: Tuple[_captions.CaptionLabel, ...],
          tables: Tuple[_tables.TableLabel, ...],
          labels: Tuple[_blocks.BlockLabel, ...]) -> Tuple[Node, ...]:
    """태그를 한 열로 합친다. 문서 순서, 태그 하나."""
    text_of: Dict[str, str] = {s.path: s.text.strip() for s in sites}
    out: Dict[str, Node] = {}

    def put(path: str, tag: str, detail: str = "", target: str = "",
            why: str = "") -> None:
        container, _ = _place(path)
        out[path] = Node(path=path, tag=tag, detail=detail,
                         depth=_depth(container), parent=container,
                         text=text_of.get(path, ""), target=target,
                         evidence=why)

    # 낮은 우선순위부터 넣어 높은 것이 덮는다
    for item in labels:
        put(item.path, item.tag_kind if hasattr(item, "tag_kind") else
            item.kind, item.detail, why=item.evidence)
    for item in tables:
        put(item.path, "table", item.kind, why=item.evidence)
    for item in captions:
        put(item.path, "caption", item.kind, target=item.target,
            why=item.evidence)
    for item in headings:
        put(item.path, "heading", str(item.level), why=item.evidence)

    return tuple(out[k] for k in sorted(out, key=_sort_key))


def missing(nodes: Tuple[Node, ...], sites: Tuple[Site, ...],
            tsites: Tuple[TableSite, ...]) -> Tuple[str, ...]:
    """IR₀ 에 있는데 열에 없는 자리. 비어 있어야 정상이다."""
    have = {n.path for n in nodes}
    want = [s.path for s in sites] + [t.path for t in tsites]
    return tuple(p for p in want if p not in have)
