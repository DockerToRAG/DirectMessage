# -*- coding: utf-8 -*-
"""D9 절 계층 트리.

**IR₀ 을 건드리지 않는다.** 노드가 블록을 품지 않고 **경로로 가리킨다.** 그래서
IR₀ 은 이 패스 전후로 바이트가 같고, 정규화 층은 `경로 → IR₀ 노드` 색인 하나로
걸어다닐 수 있다.

IR₀ 을 복제해 품는 쪽도 가능하지만 "어느 쪽이 원본인가" 가 생기고, 지금까지
쥐고 있는 두 성질(`04_check/order.py` 의 순서 무관성, `source` 추적)을 잃는다.

## 알고리즘

스택 하나다. 추론이 없다 — 입력은 D3 가 이미 정한 수준뿐이다.

    각 최상위 블록에 대해
      제목이면   level 이 top 이하인 동안 pop → top 의 자식으로 붙이고 push
      아니면     top 의 blocks 에 경로를 더한다

제목이 **표 셀 안에 있으면 이 트리에 담을 자리가 없다.** 실측: 열 문서 전부
셀 안 제목이 0개다 (`walk` 경로에 `.r` 이 들어간 D3 라벨 0건). 생기면
`walk.paragraphs` 의 경로가 `body[44].r1c0[0]` 꼴이 되므로 `_top` 이 걸러내고
보고 대상으로 남긴다.

## 수준 건너뛰기를 보정하지 않는다

명세(불변식 3)가 "보정한 사실을 기록" 이라고 적었고, 측정이 그 이유를 준다.

    L1_naive_spec    123332323432322        건너뜀 0
    L1_spec02        122332332334232        건너뜀 0
    L2_complex_spec  122333223334233323342  건너뜀 0
    L2_math_spec     1222222222             건너뜀 0
    sample           1311                   건너뜀 1건 (1→3)

**sample 의 그 1건이 `Figure 1.` 그림 캡션이 `heading 3` 로 오선언된 자리다.**
조용히 h2 로 보정하면 그 신호가 사라진다. 그래서 트리에는 h1 아래에 붙이고
`skipped=True` 를 남긴다 — 구조는 복구하고 사실은 지운다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Dict, List, Optional, Tuple

from .. import ir0
from . import headings as _headings

_TOP = re.compile(r"^body\[(\d+)\]$")


@dataclasses.dataclass(frozen=True)
class Node:
    """절 하나. 루트는 `heading=""` · `level=0` 이다."""

    heading: str = ""                      # 제목 문단의 경로
    level: int = 0
    text: str = ""
    blocks: Tuple[str, ...] = ()           # 이 절에 **직접** 속한 블록 경로
    children: Tuple["Node", ...] = ()
    skipped: bool = False                  # 원문이 수준을 건너뛴 자리

    def walk(self):
        """자기와 모든 자손을 문서 순서로 낸다."""
        yield self
        for child in self.children:
            yield from child.walk()


class _Builder:
    """쌓는 동안만 가변이다. `freeze` 가 불변 트리를 낸다."""

    def __init__(self, heading: str = "", level: int = 0, text: str = "",
                 skipped: bool = False) -> None:
        self.heading = heading
        self.level = level
        self.text = text
        self.skipped = skipped
        self.blocks: List[str] = []
        self.children: List["_Builder"] = []

    def freeze(self) -> Node:
        return Node(heading=self.heading, level=self.level, text=self.text,
                    blocks=tuple(self.blocks),
                    children=tuple(child.freeze() for child in self.children),
                    skipped=self.skipped)


def build(doc: ir0.Document,
          labels: Tuple[_headings.Label, ...]) -> Node:
    """절 트리를 세운다. 최상위 블록만 본다."""
    by_path: Dict[str, _headings.Label] = {}
    for item in labels:
        if _TOP.match(item.path):
            by_path[item.path] = item

    root = _Builder()
    stack: List[_Builder] = [root]
    for index in range(len(doc.body)):
        path = "body[%d]" % index
        found = by_path.get(path)
        if found is None:
            stack[-1].blocks.append(path)
            continue
        while len(stack) > 1 and stack[-1].level >= found.level:
            stack.pop()
        node = _Builder(heading=path, level=found.level, text=found.text,
                        skipped=found.level > stack[-1].level + 1)
        stack[-1].children.append(node)
        stack.append(node)
    return root.freeze()


def dropped(doc: ir0.Document,
            labels: Tuple[_headings.Label, ...]) -> Tuple[str, ...]:
    """트리에 담지 못한 제목의 경로. **표 셀 안의 제목이 여기 온다.**

    빈 튜플이어야 정상이다. 비지 않으면 그 문서가 셀 안에 제목을 두었다는
    뜻이고, 그것은 Layer 2 소관이므로 보고 대상이다.
    """
    return tuple(item.path for item in labels if not _TOP.match(item.path))
