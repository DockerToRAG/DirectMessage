# -*- coding: utf-8 -*-
"""Materialize — **구조를 바꾸는 유일한 층.**

명세: `02_docs/spec/materialize.md`.

```
IR₀  →  DLA(라벨)  →  태그 열  →  **여기**  →  IR₁(트리)  →  Emitter
```

## 선언적 배치

이동을 차례로 적용하지 않는다. **최종 순서를 먼저 계산하고** σ 를 원문 순서와
최종 순서의 차이에서 도출한다. 차례로 적용하면 앞 이동이 뒤 이동의 기준점을
바꿔 **규칙 순서가 결과를 바꾼다.**

인접과 정위치 판정은 **원문 순서** 기준이다.

## 잎은 IR₀ 에서만 온다

**잎은 IR₀ 에서만 온다. 그릇(Section · Title · 나뉜 표 · 상자 묶음)은 만들 수
있다.** IR₀ 에 없는 잎을 만들면 I2 의 `IR₀ 에 없는 경로` 와 I4 의 추적성이
동시에 걸린다. 필요한 것은 새 잎이 아니라 **맥락**이고, 맥락은 `attrs` 로
간다 (명세 §1-1 attrs 경계 원칙).

## 지금은 항등이다

단계 1 은 **규칙 없이 기록과 검사만** 둔다. σ 가 항등이므로 I1′ 은 현재 I1 과
같은 것을 본다. 규칙을 넣기 전에 기록과 검사를 먼저 두는 이유: 기록 없이
이동을 넣으면 **틀린 이동을 볼 수단이 없는 상태**로 구조를 바꾸게 된다 —
묶음이 읽기 순서를 바꾼 결함 2 건이 그렇게 숨어 있었다.
"""

from __future__ import annotations

import collections
import dataclasses
import re
from typing import Dict, List, Optional, Sequence, Tuple

from . import canon as _canon
from . import grid as _grid
from . import ir0
from .dla import refined
from .dla import stats as _stats
from .ir1 import tree as _tree

# 셀 경로의 마지막 칸 — `body[75].r2c1` → (`body[75]`, 2, 1)
_CELL = re.compile(r"^(.*)\.r(\d+)c(\d+)$")
# 본문 블록 `w:sdt` 의 안쪽 경로 — `body[3]sdt[0]` · `body[3]sdt[0]sdt[1]` ·
# `body[3]sdt[0].r0c0[0]`. `group(1)` 이 그 `Sdt` 블록 자신의 경로(`body[3]`)다
_IN_SDT = re.compile(r"^(body\[\d+\])sdt")

# `Move.reason` 의 **닫힌 집합**. 네 가지 중 하나로 설명되지 않는 이동은
# 규칙이 없는 이동이므로 일어나서는 안 된다.
REASONS = ("caption_of", "anchor", "nested_table", "grid")


@dataclasses.dataclass(frozen=True)
class Move:
    """재배열 하나. **옮기려면 적어야 한다.**

    `before`·`after` 는 평면 열의 색인이다 (0 시작). σ 가 평면 열의 순열이므로
    색인이 가장 적게 적는 방법이다.
    """

    id: str
    before: int
    after: int
    reason: str

    def __post_init__(self) -> None:
        if self.reason not in REASONS:
            raise ValueError("모르는 이유: %s" % self.reason)


# `Reshape` 의 종류와 그 까닭 — **둘 다 닫힌 집합**이다. 여기 없는 종류나
# 까닭으로 설명되는 변형은 규칙이 없는 변형이므로 일어나서는 안 된다.
#
#     unwrap     풀리는 표 (D-91 · D-145). 까닭은 **어느 갈래로 풀렸는가** —
#                `tree._unwrapped` 가 푸는 갈래 넷이다. 퇴화 표는 DLA 가
#                적은 사유(`TableLabel.unwrap_why`), 격자 · 키-값 표는 그 종류
#     edge_row   표 묶음 밖에 놓이는 가장자리 행 (D-48 규칙 1 · D-146)
#     split      표를 나누는 묶음 — 그 묶음의 행이 조각 사이에 놓인다 (D-130)
#     box_group  닻 문단 하나에 붙은 글상자를 상자 묶음 하나로 (D-138) —
#                무엇을 은 닻 문단 경로다
RESHAPES = {
    "unwrap": ("(가) 1×1", "(나) 정렬용", "grid", "key_value"),
    "edge_row": ("D-48 규칙 1",),
    "split": ("D-130",),
    "box_group": ("D-138",),
}


@dataclasses.dataclass(frozen=True)
class Reshape:
    """순서를 바꾸지 않는 구조 변형 하나 (D-141 보류 · 회의록 §3 끝).

    **무엇을**(`path` — IR₀ 의 표 경로 · `rows` — 그 표의 행. 상자 묶음은 닻
    문단 경로) · **어떻게**(`kind`) · **왜**(`why`). 순서를 바꾸지 않으므로
    `Move` 가 아니다 — 잎 순서는 그대로이고 IR₁ 의 묶음 모양만 바뀐다.

    **출력(ℓ · E)은 이 기록을 읽지 않는다** (지시문 §4). 읽는 곳은 검사기
    (`04_check/ir1.py`)이고, 트리가 기록대로 변형됐는지 견준다.
    """

    path: str
    kind: str
    why: str
    rows: Tuple[int, ...] = ()

    def __post_init__(self) -> None:
        if self.kind not in RESHAPES:
            raise ValueError("모르는 구조 변형: %s" % self.kind)
        if self.why not in RESHAPES[self.kind]:
            raise ValueError("모르는 까닭: %s · %s" % (self.kind, self.why))


@dataclasses.dataclass(frozen=True)
class Result:
    """Materialize 의 산출물. **순서와 그 순서를 설명하는 기록**, 그리고 트리."""

    nodes: Tuple[refined.Node, ...] = ()
    moves: Tuple[Move, ...] = ()
    # 순서를 바꾸지 않는 구조 변형의 기록 — `moves` 와 나란히 둔다
    # (D-141 보류). 출력은 읽지 않는다
    reshapes: Tuple[Reshape, ...] = ()
    # 규칙이 자리를 찾지 못한 곳. 진단으로 간다 — 추측으로 메우지 않는다
    notes: Tuple[str, ...] = ()
    # IR₁ — 최종 태그 열(`nodes`)을 묶은 트리. **여기서 한 번 만든다**
    # (D-127). Emitter 와 검사기는 다시 만들지 않고 이것을 읽는다
    tree: Optional[_tree.Group] = None


def span(order: Sequence[str], path: str) -> List[str]:
    """`path` 와 그 자손의 **연속 구간**. 경로 접두어가 자손을 가른다.

    잎이면 자기 하나다. 표면 셀을 데리고 있다. 중첩 깊이와 무관하게 쓰인다 —
    격자 안의 캡션(잎)과 중첩 표(셀 8개)가 같은 함수로 풀린다.
    """
    try:
        start = list(order).index(path)
    except ValueError:
        return []
    end = start + 1
    while end < len(order) and order[end].startswith(path + "."):
        end += 1
    return list(order[start:end])


def sigma(order: Sequence[str], moves: Sequence[Move]) -> List[str]:
    """기록으로 σ 를 **재구성**한다. 명세 §1-3 의 1·2 단계다.

    기록된 뿌리의 **블록**을 `after` 자리에 놓고, 움직이지 않은 것을 남은
    자리에 원문 상대 순서로 채운다. 이것이 실제 최종 순서와 달라야 할 이유가
    없고, 다르면 **기록되지 않은 순서 변화**다.

    ## 왜 블록 단위인가

    노드 단위로 두면 표를 옮길 때 셀마다 기록해야 한다 — 중첩 표 하나가 기록
    9 건이 된다. 그보다 나쁜 것은 **기록이 규칙과 어긋나는 것**이다. 규칙은
    "표를 옮긴다" 인데 기록은 "노드 9 개를 옮긴다" 가 되어, 기록을 읽어도
    어느 규칙이 왜 적용됐는지 알 수 없다.

    블록은 자손을 데리고 다니므로 **기록 하나가 규칙 한 번**에 대응한다.
    """
    slots: List[str] = [""] * len(order)
    moved = set()
    for move in moves:
        block = span(order, move.id)
        moved.update(block)
        for offset, name in enumerate(block):
            if 0 <= move.after + offset < len(slots):
                slots[move.after + offset] = name
    rest = (name for name in order if name not in moved)
    for index in range(len(slots)):
        if not slots[index]:
            slots[index] = next(rest, "")
    return slots


# 그림 계열 캡션의 `detail`. 표 계열은 `table` 하나다.
_FIGURE = ("figure", "chart")


def _blocks(nodes: Sequence[refined.Node]):
    """연속한 평면 열을 **블록**으로 끊는다. 블록 = 뿌리 + 그 자손.

    표는 셀을 데리고 다녀야 하므로 하나로 묶는다 — 캡션을 표 앞으로 옮길 때
    셀이 뒤에 남으면 표가 쪼개진다. 경로 접두어가 자손을 가른다
    (`body[23].r0c0[0]` 은 `body[23].` 로 시작하고 `body[24]` 는 아니다).
    """
    out = []
    index = 0
    while index < len(nodes):
        root = nodes[index]
        end = index + 1
        while end < len(nodes) \
                and nodes[end].path.startswith(root.path + "."):
            end += 1
        out.append((root, list(nodes[index + 1:end])))
        index = end
    return out


def _pairs(nodes: Sequence[refined.Node]) -> Dict[str, str]:
    """`caption_of` 를 **양방향** 맵으로. 대상이 열에 없으면 넣지 않는다."""
    here = {node.path for node in nodes}
    found: Dict[str, str] = {}
    for node in nodes:
        if node.tag != "caption" or not node.target:
            continue
        if node.target not in here or node.target in found:
            continue
        found[node.path] = node.target
        found[node.target] = node.path
    return found


def _arrange(nodes: Sequence[refined.Node], pairs: Dict[str, str],
             placed: List[str]) -> List[refined.Node]:
    """한 레벨을 배치하고 블록 안쪽으로 재귀한다. **M2′ 종류별 정위치.**

        표 계열 캡션    대상 **바로 앞**
        그림 계열 캡션   대상 **바로 뒤**

    "캡션 + 대상" 을 **한 단위**로 묶고 단위를 원문에서 더 앞선 구성원의
    자리에 놓는다. 단위 안의 순서는 위 규칙이 정한다.

    단위로 묶지 않으면 "대상 바로 뒤" 라는 자리가 다른 이동에 따라 흔들린다.
    묶으면 단위 안은 규칙이, 단위 사이는 원문 순서가 정하므로 계산이 한 번에
    끝난다 — **차례로 적용하지 않는다.**

    `placed` 에는 **규칙이 자리를 정한** 캡션을 적는다. 원문에서 이미 정위치면
    적지 않는다 — 규칙이 손대지 않았다는 뜻이다.
    """
    blocks = _blocks(nodes)
    where = {root.path: index for index, (root, _) in enumerate(blocks)}
    out = []
    used = set()
    for index, block in enumerate(blocks):
        root, kids = block
        if root.path in used:
            continue
        mate = pairs.get(root.path)
        if mate is None or mate not in where:
            out.append(block)
            used.add(root.path)
            continue
        other = blocks[where[mate]]
        if root.tag == "caption":
            caption, target = block, other
        else:
            caption, target = other, block
        if caption[0].detail in _FIGURE:
            first, second = target, caption
        else:
            first, second = caption, target
        # 원문에서 이미 정위치였나 — **판정은 원문 순서 기준**이다
        want = (where[first[0].path] + 1 == where[second[0].path])
        if not want:
            placed.append(caption[0].path)
        out.extend((first, second))
        used.add(root.path)
        used.add(mate)

    flat: List[refined.Node] = []
    for root, kids in out:
        flat.append(root)
        if kids:
            flat.extend(_arrange(kids, pairs, placed))
    return flat


def _attr(node: refined.Node, name: str) -> str:
    for key, value in node.attrs:
        if key == name:
            return value
    return ""


def _anchor(nodes: List[refined.Node],
            placed: List[str]) -> List[refined.Node]:
    """M3 — 떠 있는 그림이 든 글자 문단을 `attrs.anchor` 에 적는다.

    떠 있는 그림은 **화면 차례**로 나간다 (D-166) — 첫 글자보다 앞에 놓인
    그림은 글자 줄 앞, 그 밖은 글자 줄 뒤. 그림마다 가르고 글자 줄은 끊지
    않는다. 가르는 것은 ℓ(`lower.paragraph`)이다 — 문단 안의 인라인 차례는
    IR₀ 에 있고 이 패스는 정제 노드만 받는다. 둘이 **한 문단 안**에 있어서
    노드 사이의 자리가 바뀌지 않는다 — 바뀌는 것은 문단 안의 순서다.
    값 `after_text` 는 D-166 전의 규칙("늘 글자 뒤")에서 온 이름이다 — 지금은
    "떠 있는 그림이 든 문단" 이라는 표시다.

    ## 왜 노드를 쪼개지 않는가

    쪼개면 IR₀ 에 없는 잎이 생기고 I2 의 `IR₀ 에 없는 경로` 와 I4 의
    추적성이 동시에 걸린다 (명세 §1-1). 필요한 것은 노드가 아니라 **맥락**이고,
    맥락은 `attrs` 로 간다. Emitter 는 자기 노드의 `attrs` 만 읽어 두 블록으로
    낸다.

    ## Q4 — 대상이 쪼개지면 종류가 맞는 쪽을 따라간다 · 어기는 자리는 받았다

    그림이 첫 글자보다 앞에 놓인 문단이 그림 캡션의 대상이면, 화면 차례로
    낸 그 문단의 글자 줄이 그림과 캡션 사이에 낀다 — `L2_complex_spec` 의
    `body[65]` 는 `body[64]` 를 대상으로 하는 **그림** 캡션이고 그 꼴이다.
    "늘 글자 뒤" 는 그 자리 때문에 골랐던 것이다. 화면 차례가 앞선다고
    사용자가 정했고 그 자리는 받았다 (D-166).

    ## σ 가 볼 수 없는 변화다

    그림은 글자를 담지 않으므로 문단 안의 순서를 바꿔도 `text` 가 같다. I1′
    이 못 본다. 그래서 `attrs` 에 적어 **보이게** 두고, 기록도
    `before == after` 로 남긴다 — 규칙이 손댄 자리가 이동 기록에 나타난다.
    """
    out = []
    for node in nodes:
        if _attr(node, "anchored") == "1" and node.text.strip():
            out.append(dataclasses.replace(
                node, attrs=tuple(sorted(node.attrs
                                         + (("anchor", "after_text"),)))))
            placed.append(node.path)
        else:
            out.append(node)
    return out


def _first_text(nodes: Sequence[refined.Node], cell: str) -> str:
    """셀 안의 **첫 글자 있는 노드**의 텍스트."""
    for node in nodes:
        if node.parent == cell and node.text.strip():
            return node.text.strip()
    return ""


def _extract_nested(nodes: List[refined.Node], tables, tsites,
                    placed: List[str], notes: List[str]):
    """M4 — `table/data` 셀 안의 중첩 표를 바깥 표 단위 뒤로 뺀다.

    표를 셀 안에 두면 GFM 으로 낼 수 없고, 셀 안에서 평탄화하면 행·열 관계가
    한 칸에 뭉개진다. 꺼내는 것이 **둘 다 피하는 유일한 길**이다.

    **새 잎을 만들지 않는다** — 잎은 IR₀ 에서만 온다. 맥락은 `attrs` 로
    간다 (명세 §1-1).

        추출한 표        origin_number · origin_seq · origin_row · origin_col
        앞 문단          ref_to

    `attrs` 가 (이름, 값) 쌍이므로 `origin` 을 평평하게 펴서 적는다. 덤프에서
    읽기 쉽고 정렬이 결정적이다.
    """
    # **표로 나가는 표**의 경로 — 풀리지 않는 표다 (D-91). 풀지는
    # `tree._unwrapped` **한 곳**이 정한다 — IR₁ 이 표 묶음을 지을 때 쓰는
    # 그 함수다. 두 벌이면 한쪽만 고쳐진다. 전에는 `data` 뿐이어서 퇴화
    # 표가 표로 남자 그 안의 중첩 표가 꺼내지지 않고 **글자가 사라졌다** —
    # I8 이 2건으로 잡았다 (`textbox-table` 의 `InnerA1`·`InnerB1`)
    as_table = {node.path for node in nodes
                if node.tag == "table" and not _tree._unwrapped(node)}
    kind = {item.path: item.kind for item in tables}
    shape = {site.path: site.table for site in tsites}
    number = {node.target: _attr(node, "number")
              for node in nodes if node.tag == "caption" and node.target}

    order = [node.path for node in nodes]
    by_path = {node.path: node for node in nodes}
    seen = collections.Counter()
    plan = []
    for node in nodes:
        if node.tag != "table":
            continue
        cell = _CELL.match(node.parent)
        if not cell:
            continue                       # 셀 안이 아니다 — 최상위 표
        outer = cell.group(1)
        if outer not in as_table:
            continue                       # 풀리는 표 — 셀이 블록이 된다
        seen[outer] += 1
        plan.append((node, outer, int(cell.group(2)), int(cell.group(3)),
                     seen[outer]))

    if not plan:
        return nodes

    out = list(nodes)
    for node, outer, row, col, seq in plan:
        head = (_stats.header_row(shape[outer])
                if outer in shape else False)
        # 부모 캡션 번호가 없으면 라벨(`중첩 표 6-1`)을 만들 수 없다.
        # **추측으로 메우지 않고 진단으로 보낸다** — `number` 패턴을 넓히는
        # 것이 대안이지만 넓히면 낱말 목록이 자라고 반증할 오라클이 없다.
        if not number.get(outer, ""):
            notes.append("%s — 부모 표 %s 의 캡션 number 가 없어 중첩 표 "
                         "라벨을 만들 수 없다" % (node.path, outer))
        origin = (
            ("origin_number", number.get(outer, "")),
            ("origin_seq", str(seq)),
            ("origin_row", _first_text(nodes, "%s.r%dc0" % (outer, row))),
            ("origin_col",
             _first_text(nodes, "%s.r0c%d" % (outer, col)) if head else ""),
        )
        # 중첩 표 **바로 앞** 문단에 참조를 싣는다
        mine = order.index(node.path)
        ahead = next((order[i] for i in range(mine - 1, -1, -1)
                      if by_path[order[i]].parent == node.parent), "")
        if ahead:
            out = [dataclasses.replace(
                item, attrs=tuple(sorted(item.attrs
                                         + (("ref_to", node.path),))))
                   if item.path == ahead else item for item in out]
        else:
            notes.append("%s — 중첩 표 앞에 문단이 없어 참조를 걸 자리가 없다"
                         % node.path)

        block = span([item.path for item in out], node.path)
        rest = [item for item in out if item.path not in set(block)]
        moving = [dataclasses.replace(item, attrs=tuple(sorted(
                      item.attrs + origin)), parent=by_path[outer].parent)
                  if item.path == node.path else item
                  for item in out if item.path in set(block)]
        # 바깥 표 **단위**의 끝 뒤에 놓는다 — 단위는 캡션 + 표 + 셀이다
        unit = set(span([item.path for item in out], outer))
        unit.update(p for p, t in number.items() if p == outer)
        unit.update(node.path for node in nodes
                    if node.tag == "caption" and node.target == outer)
        last = max((i for i, item in enumerate(rest)
                    if item.path in unit), default=-1)
        out = rest[:last + 1] + moving + rest[last + 1:]
        placed.append(node.path)
    return out


def _label(node: refined.Node) -> str:
    """중첩 표의 번호 라벨. `6-1` 꼴. 번호가 없으면 순번만."""
    number = _attr(node, "origin_number")
    seq = _attr(node, "origin_seq")
    return "%s-%s" % (number, seq) if number else seq


def _serve(nodes: List[refined.Node]) -> List[refined.Node]:
    """Emitter 가 **자기 노드만 보고** 낼 수 있도록 맥락을 싣는다.

    Emitter 는 폴드다 — 다른 노드의 라벨이나 내용을 읽어 판단하지 않는다
    (`emitter.md` §1). 그래서 이웃을 읽어야만 알 수 있는 둘을 여기서 옮긴다.

        alt        그림의 alt 는 **캡션 글자**다. 캡션이 가진 것을 대상으로
        ref_label  참조 문구의 번호는 **가리키는 표**의 `origin_*` 에 있다

    **새 판정이 아니다.** `alt` 는 `caption_of` 간선의 반대 방향이고,
    `ref_label` 은 `origin_*` 을 문구 조각으로 조립한 것이다. 판단은 이미
    DLA·M4 가 했고 여기서는 자리만 옮긴다.
    """
    alt = {}
    for node in nodes:
        if node.tag == "caption" and node.target and node.text.strip():
            alt.setdefault(node.target, node.text.strip())
    label = {node.path: _label(node) for node in nodes
             if _attr(node, "origin_seq")}

    out = []
    for node in nodes:
        extra = ()
        if node.path in alt and node.tag in ("figure", "chart"):
            extra += (("alt", alt[node.path]),)
        pointed = _attr(node, "ref_to")
        if pointed and label.get(pointed):
            extra += (("ref_label", label[pointed]),)
        out.append(dataclasses.replace(
            node, attrs=tuple(sorted(node.attrs + extra))) if extra else node)
    return out


# 퇴화 표 — 격자가 사라지고 칸이 블록이 되는 표다. `grid` 는 **들지 않는다**
# (그림 격자는 칸마다 그림 하나이고 한 줄로 이으면 그림이 한 줄에 몰린다)
_DEGEN = ("degenerate_row", "degenerate_col")


def _rowwise(nodes: List[refined.Node]) -> List[refined.Node]:
    """M6 — 한 행을 **한 줄로 낼 표**에 표시를 싣는다 (D-18 · D-73).

    풀기만 하면 `문서번호` · `:` · `Tech-2026-12121` 이 **블록 셋**이 되어 키와
    값이 끊긴다. 청킹에서 서로를 잃으므로 한 행을 한 줄로 내야 한다.

    **순서를 바꾸지 않는다** — 표시만 싣는다. 그래서 Move 를 기록하지 않는다.
    행 묶음을 만드는 것은 IR₁(`ir1/tree.py`)이고, 이어 붙이는 것은
    Emitter 다. 여기서는 **어느 표가 그 대상인가**만 말한다.

    `attrs` 로 가는 이유는 경계 원칙(D-05)이다 — Emitter 와 IR₁ 이 DLA 의 라벨
    어휘를 다시 읽지 않게, 판정 결과를 노드에 실어 보낸다.

    ## 퇴화 표 (U-2 규칙 ② · D-73)

    퇴화 표의 칸도 풀면 블록이 되므로 같은 손해를 본다 — `One` · `Row` ·
    `Table` 이 블록 셋이 되어 한 행이었다는 사실이 사라진다. 그래서
    `row_join` 을 함께 싣고, **`' | '` 로 이으라**는 뜻의 `row_pipe` 를
    더한다. `key_value` 는 공백으로 잇는다 (D-18 의 `문서번호 : 값`).

    **이을지 말지는 여기서 정하지 않는다.** 칸마다 블록이 하나뿐인지는
    렌더링 결과를 세어야 알 수 있고 그것은 Emitter 의 일이다.
    """
    out = []
    for node in nodes:
        extra = ()
        if node.tag == "table":
            if node.detail == "key_value":
                extra = (("row_join", "1"),)
            elif node.detail in _DEGEN and _tree._unwrapped(node):
                # **퇴화 표도 행을 묶는다** (U-2 규칙 ② · D-73). `row_pipe`
                # 가 "이을 때 `' | '` 로 잇는다" 를 말한다 — 이을지 말지는
                # Emitter 가 칸마다의 블록 수를 보고 정한다
                #
                # **풀리는가를 함께 본다** (D-91 · D-92) — 판정은
                # `tree._unwrapped` 한 곳이다. U-2 ② 는 **(가)·(나)로 풀리는
                # 표에만** 적용된다 — 표로 남는 퇴화 표에 이 표시를 실으면
                # 행이 `' | '` 로 이어진 **한 칸**이 되어 GFM 표가 깨진다
                extra = (("row_join", "1"), ("row_pipe", "1"))
        out.append(dataclasses.replace(
            node, attrs=tuple(sorted(node.attrs + extra))) if extra else node)
    return out


def _plan(table, edge, full, reasons=None) -> Dict[str, str]:
    """R1 의 계획. **사이의 전폭 행에서는 자르지 않는다** (D-48) — 위·아래
    열 경계가 서로 포함 관계가 아닐 때만 나눈다 (D-130 · `_splits`).

    자르려면 뒤 조각의 **머리**를 알아야 하고, 머리 판정이 불안정한 한
    자르기는 추론을 늘린다. 실측으로 겪은 네 갈래가 전부 "사이에서 자른다"
    에서 나왔다 (`DECISIONS.md` D-48 의 A~D). 열 구조가 다르면 아래 조각이
    위 머리를 쓰지 않으므로 나눠도 머리 판정이 필요 없다 (D-130).

    싣는 것. `own`·`carry`·`thin`·`r1_head`·`r1_line` 은 **없다.**

        r1_cut    문단으로 꺼낼 행 — 맨 앞·맨 뒤의 전폭 행 (내용 있음)
        r1_drop   버릴 행 — 맨 앞·맨 뒤의 전폭 행 (빈 행)
        r1_keep   표 안에 남기고 **글자를 한 번만** 낼 전폭 행 (사이의 전부)
        r1_split  표를 나누는 행 — 나누는 묶음의 전폭 행 전부 (빈 것 포함)
        r1_rows   표의 행 수 — 나눌 때만. 마지막 조각이 어디까지인지
                  IR₁ 이 이 값으로 안다 (조각은 담는 행을 밝힌다)

    사이의 **빈** 전폭 행은 아무 표시도 하지 않는다 — 표 안의 빈 행으로
    그대로 둔다. 되풀이해도 전부 빈 칸이라 출력이 같다. 나누는 묶음의 빈
    행은 `r1_split` 이다 — 표 밖이고 낼 글자가 없다.

    `reasons` 를 주면 `(행, 사유)` 를 담는다. `edge`·`keep`·`split` 이고
    측정용이다.

    ## 가장자리를 **읽는다** (T2-2 · D-50)

    전에는 `roles` 로 "맨 앞·맨 뒤" 를 다시 셌다. 이제 **격자가 낸 것을
    읽는다** — `canon.analyze` 가 내고 D1 이 `TableLabel.edge`·`full` 로
    적고 여기서 읽는다. 판정이 두 벌이면 한쪽만 고쳐져 갈린다.

    바뀐 것 둘.

        · **가장자리의 완전히 빈 행도 버린다** (결정 1 — 떼어 낸다)
        · 전폭 행을 **행 밖 칸(`·`)을 고려해** 인식한다 (F-25 의 4표)
    """
    cut, drop, keep = [], [], []
    split = _splits(table, edge, full)
    for index in range(len(table.rows)):
        content = any(_canon.filled(cell)
                      for cell in table.rows[index].cells)
        if index in edge:                                   # 규칙 1
            (cut if content else drop).append(index)
            if reasons is not None:
                reasons.append((index, "edge"))
            continue
        if index not in full:
            continue
        if index in split:                                  # D-130
            if reasons is not None:
                reasons.append((index, "split"))
            continue
        if reasons is not None:                             # 규칙 2
            reasons.append((index, "keep"))
        if content:
            keep.append(index)                              # 규칙 3 · F-21

    out = {}
    if cut:
        out["r1_cut"] = ",".join(str(i) for i in cut)
    if drop:
        out["r1_drop"] = ",".join(str(i) for i in drop)
    if keep:
        out["r1_keep"] = ",".join(str(i) for i in keep)
    if split:
        out["r1_split"] = ",".join(str(i) for i in split)
        out["r1_rows"] = str(len(table.rows))
    return out


def _splits(table, edge, full) -> List[int]:
    """표를 나누는 행 (D-130). 격자는 **`canon` 한 벌**이다.

        가운데 전폭 행  D1 이 낸 `full` 가운데 첫 본문 행과 마지막 본문 행
                        사이의 것 (D-50 — 다시 세지 않는다. 가장자리 `edge`
                        밖이 곧 첫 ~ 마지막 본문 행이다)
        묶음            연속한 가운데 전폭 행
        위 구역         첫 본문 행(또는 직전에 나눈 묶음 다음 행)부터 이 묶음
                        앞까지 — **누적**한다. 머리 행이 위 구역에 있어야
                        "아래가 머리에 묶여 있는가" 를 본다
        아래 구역       이 묶음 다음 행부터 다음 묶음 앞까지 (마지막 묶음이면
                        마지막 본문 행까지)
        열 경계         구역의 행마다 원점이 바뀌는 자리(`canon.row_bounds`)
                        의 합집합
        나눈다          위 ⊄ 아래 ∧ 아래 ⊄ 위

    같다 · 아래 ⊂ 위(병합 · 소계로 줄었다) · 위 ⊂ 아래(아래가 위 칸을 잘게
    나눠 쓴다)는 지금처럼 표 안에 둔다 (D-48). `grid.columns` 를 쓰지
    않는다 — `gridSpan` 기준이라 병합의 원점을 보지 않는다.
    """
    inner = [r for r in range(len(table.rows)) if r not in edge]
    bands: List[List[int]] = []
    for row in inner:
        if row not in full:
            continue
        if bands and bands[-1][-1] + 1 == row:
            bands[-1].append(row)
        else:
            bands.append([row])
    if not bands:
        return []
    mark, origin, width, _note = _canon.build(table)

    def cols(rows) -> set:
        found = {0, width}
        for row in rows:
            found.update(_canon.row_bounds(mark[row], origin[row], width))
        return found

    out: List[int] = []
    start = inner[0]
    for at, band in enumerate(bands):
        stop = bands[at + 1][0] if at + 1 < len(bands) else inner[-1] + 1
        upper = cols(range(start, band[0]))
        lower = cols(range(band[-1] + 1, stop))
        if not upper <= lower and not lower <= upper:
            out.extend(band)
            start = band[-1] + 1
    return out


def _split_full(nodes: List[refined.Node], tables, tsites
                ) -> List[refined.Node]:
    """`data` 표에 R1 의 조각 계획을 싣는다 (D-42). **순서를 바꾸지 않는다.**"""
    sites = {getattr(site, "path", ""): getattr(site, "table", None)
             for site in tsites}
    want = {}
    for label in tables:
        if getattr(label, "kind", "") != "data":
            continue
        table = sites.get(label.path)
        if table is None:
            continue
        edge = set(getattr(label, "edge", ()) or ())
        full = set(getattr(label, "full", ()) or ())
        if not edge and not full:
            continue
        got = _plan(table, edge, full)
        if got:
            want[label.path] = got
    if not want:
        return nodes
    out = []
    for node in nodes:
        got = want.get(node.path)
        if got is None or node.tag != "table":
            out.append(node)
            continue
        out.append(dataclasses.replace(
            node, attrs=tuple(sorted(node.attrs + tuple(got.items())))))
    return out


def _carry_pages(nodes, pages):
    """쪽 라벨을 **노드 속성으로 싣는다** (D-35). 쪽을 바꾸지 않는다.

    `page` 는 **쪽을 여는 블록에만** 붙인다 — 모든 노드에 붙이면 `attrs` 가
    무거워지고 Emit 이 이웃을 견줘야 한다. 여는 자리에만 있으면 Emit 은
    "속성이 있으면 표식을 낸다" 로 끝난다 (D-05 폴드 원칙).

    `page_span` 은 **두 쪽 이상 걸친 블록에만** 붙인다. 실측으로 402 개다.

    **자리를 옮긴 노드는 원래 위치의 쪽을 유지한다** — 여기서 싣는 값이
    `P₁` 이 준 그대로이고, `_arrange`·`_anchor` 가 옮겨도 속성은 따라간다.

    **블록 `Sdt` 의 라벨은 그 안쪽 첫 노드가 싣는다** (F-113). 라벨은
    본문 블록(`body[N]`)에 붙는데 IR₁ 에는 `Sdt` 자신의 노드가 없고 안쪽
    블록(`body[N]sdt[k]`)만 있다 — 싣지 않으면 그 `Sdt` 가 연 쪽과 걸친 쪽의
    표식이 사라진다. 첫 노드는 문서 순서로 첫째다(`nodes` 의 차례).
    """
    if not pages:
        return nodes
    opens: Dict[str, Tuple[str, str]] = {}
    previous = 0
    for label in pages:
        extra = []
        if label.page > previous:
            extra.append(("page", str(label.page)))
        if label.span[1] > label.span[0]:
            extra.append(("page_span", "%d-%d" % label.span))
        if extra:
            opens[label.path] = tuple(extra)
        # **`page` 로 올린다. `span[1]` 로 올리면 안 된다** (F-28 · D-54).
        #
        # 표식의 뜻은 "다음 블록이 이 쪽에서 **시작한다**" 다. `span[1]` 로
        # 올리면 1~2쪽에 걸친 블록이 `previous` 를 2 로 밀어, 실제로 2쪽을
        # 여는 다음 블록이 `2 > 2` 로 걸러진다. 실측 — 표식 395개가
        # 사라졌다 (우리 1 · 외부 394).
        #
        # 블록 **안에서만** 지나간 쪽은 지금처럼 건너뛴다 (D-35) — 그 쪽에서
        # 시작하는 블록이 없으므로 표식을 낼 자리가 없다.
        previous = max(previous, label.page)
    out = []
    wrapped: set = set()             # 안쪽 첫 노드를 이미 만난 `Sdt` 블록
    for node in nodes:
        extra = opens.get(node.path)
        found = _IN_SDT.match(node.path)
        if extra is None and found and found.group(1) not in wrapped:
            extra = opens.get(found.group(1))
        if found:
            wrapped.add(found.group(1))
        if extra:
            node = dataclasses.replace(
                node, attrs=tuple(sorted(node.attrs + extra)))
        out.append(node)
    return tuple(out)


def apply(nodes: Tuple[refined.Node, ...], tables: Sequence[object] = (),
          tsites: Sequence[object] = (),
          pages: Sequence[object] = ()) -> Result:
    """평면 열을 배치한다. **선언적이다** — 최종 순서를 먼저 계산한다.

    σ 는 원문 순서와 최종 순서의 차이에서 도출한다. 기록하는 것은 **규칙이
    자리를 정한 노드**이고, 그 때문에 밀려난 노드는 적지 않는다 — σ 재구성이
    움직이지 않은 노드를 원문 상대 순서로 채우므로 자동으로 맞는다.

    그래서 기록은 `before == after` 일 수 있다. "규칙이 여기 놓았고 자리는
    그대로" 라는 뜻이다. 규칙이 바뀌면 움직일 자리이므로 적어 둔다.
    """
    nodes = _carry_pages(nodes, pages)
    pairs = _pairs(nodes)
    moved: List[str] = []
    final = _arrange(nodes, pairs, moved)
    anchored: List[str] = []
    final = _anchor(final, anchored)
    nested: List[str] = []
    notes: List[str] = []
    final = _extract_nested(final, tables, tsites, nested, notes)
    final = _rowwise(final)
    final = _split_full(final, tables, tsites)
    final = _serve(final)

    first = {node.path: index for index, node in enumerate(nodes)}
    last = {node.path: index for index, node in enumerate(final)}
    record = ([(path, "caption_of") for path in moved]
              + [(path, "anchor") for path in anchored]
              + [(path, "nested_table") for path in nested])
    moves = tuple(Move(id=path, before=first[path], after=last[path],
                       reason=reason)
                  for path, reason in sorted(record,
                                             key=lambda x: (last[x[0]], x[1])))
    done = tuple(final)
    sites = {getattr(site, "path", ""): getattr(site, "table", None)
             for site in tsites}
    return Result(nodes=done, moves=moves, notes=tuple(notes),
                  reshapes=_reshapes(done, tables),
                  tree=_laid(_tree.build(done), sites,
                             {node.path: node for node in done}))


def _laid(group: _tree.Group, sites, nodes) -> _tree.Group:
    """표 묶음마다 **병합 원형**을 싣는다 (D-136). 묶음 모양 · 순서는 그대로다.

    묶는 것은 `ir1/tree.py` 이고 그 모듈은 IR₀ 를 읽지 않는다. 원형은 IR₀
    기하에서 오므로 IR₀ 표(`tsites`)를 가진 M 이 트리를 다 지은 뒤에 싣는다.
    IR₀ 표를 받지 못한 표 묶음은 원형이 없고, ℓ 은 원형이 없는 표를 내지
    않는다.
    """
    kids = [_laid(item, sites, nodes) if isinstance(item, _tree.Group)
            else item for item in group.members]
    extra = {}
    if any(new is not old for new, old in zip(kids, group.members)):
        extra["members"] = tuple(kids)
    if group.kind == "table" and sites.get(group.head) is not None:
        extra["layout"] = _layout(sites[group.head], nodes.get(group.head),
                                  group.rows, group.head)
    return dataclasses.replace(group, **extra) if extra else group


def _layout(table: ir0.Table, node, rows: Sequence[int],
            path: str) -> _tree.Layout:
    """표 묶음 하나의 원형 — 표로 내는 행 · 논리 열 수 · 원점 + 덮는 범위.

    **표로 내는 행**은 묶음이 담는 행(나뉜 표의 조각 · D-130) 또는 표의 모든
    행에서 R1 계획이 표 밖으로 보낸 가장자리 행(`r1_cut` 꺼냄 · `r1_drop`
    버림 · D-48 규칙 1)을 뺀 것이다. 가장자리 행은 표의 앞 · 뒤에만 있으므로
    남는 행은 이어져 있다.

    자리마다의 원점은 `grid.layout` 한 벌로 잰다 (D-39 — 두 벌로 두지
    않는다). 같은 원점이 행 안에서 이어진 열 구간을 원형 하나로 두고, 바로 앞
    행에 같은 원점 · 같은 열 구간이 있으면 그 원형의 행을 늘린다.
    """
    stop = set()
    if node is not None:
        stop = set(_tree._marks(node, "r1_cut")) \
            | set(_tree._marks(node, "r1_drop"))
    lines = tuple(index for index in (rows or range(len(table.rows)))
                  if index not in stop)
    shape = _grid.layout(table, lines)
    width = len(shape[0]) if shape else 0
    where = {}
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            where[id(cell)] = "%s.r%dc%d" % (path, r, c)
    found: List[List] = []                 # [원점, 첫 행, 끝 행, 첫 열, 끝 열]
    open_: Dict[Tuple[str, int, int], int] = {}
    for place, line in enumerate(shape):
        here: Dict[Tuple[str, int, int], int] = {}
        column = 0
        while column < width:
            cell = line[column]
            end = column + 1
            while end < width and line[end] is cell:
                end += 1
            if cell is not None:
                key = (where[id(cell)], column, end)
                if key in open_:
                    found[open_[key]][2] = lines[place]
                    here[key] = open_[key]
                else:
                    found.append([key[0], lines[place], lines[place],
                                  column, end])
                    here[key] = len(found) - 1
            column = end
        open_ = here
    return _tree.Layout(
        lines=lines, width=width,
        merges=tuple(_tree.Merge(origin=one[0], rows=(one[1], one[2]),
                                 cols=(one[3], one[4])) for one in found))


def _reshapes(nodes: Sequence[refined.Node],
              tables: Sequence[object] = ()) -> Tuple[Reshape, ...]:
    """구조 변형 기록 — 트리가 **할 변형**을 판정에서 적는다 (D-141 보류).

    판정을 새로 하지 않는다. 표를 풀지는 `tree._unwrapped` 가, 어느 행이 표
    묶음 밖에 놓이는지는 `tree._taken` 이 R1 계획(`_plan`)을 읽어 정한다 —
    트리가 쓰는 그 함수를 그대로 부른다. 검사기가 트리의 **모양**과 견주므로
    트리를 짜는 쪽(`_pair` · `_table_group`)이 기록과 다르게 움직이면 잡힌다.

    **버리는 행**(`r1_drop`)은 트리가 표 묶음 밖에 둘 때만 적는다 — 꺼낸 행과
    표 가장자리 사이에 있으면 잎 순서(I1′ (c)) 때문에 함께 나간다. 표 묶음
    안에 남는 버리는 행은 트리가 바꾸지 않았으므로 적지 않는다 (ℓ 이 R1
    계획을 보고 내지 않는다).

    **나누기**(D-130)는 나누는 묶음 하나에 기록 하나다 — 행은 그 묶음의 행
    전부(빈 것 포함)이고 묶음은 `tree._bands` 가 R1 계획에서 읽는다.

    **상자 묶음**(D-138)은 닻 문단 하나에 기록 하나다 — 그 닻의 상자 블록
    가운데 상자에 남는 잎(`tree._box_of` — M 이 옮긴 잎은 빠진다)이 있으면
    적는다. 본문만 적는다 — 파트(머리말 · 꼬리말 · 각주)는 묶지 않는다.
    """
    why = {getattr(label, "path", ""): getattr(label, "unwrap_why", "")
           for label in tables}
    out: List[Reshape] = []
    anchors = set()
    for node in nodes:
        box = _tree._box_of(node)
        if box and box[0] not in anchors \
                and _tree._part_head(node) == "body":
            anchors.add(box[0])
            out.append(Reshape(path=box[0], kind="box_group", why="D-138"))
        if node.tag != "table":
            continue
        if _tree._unwrapped(node):
            out.append(Reshape(path=node.path, kind="unwrap",
                               why=(why.get(node.path, "")
                                    if node.detail in _DEGEN
                                    else node.detail)))
            continue
        head, rear = _tree._taken(node)
        out.extend(Reshape(path=node.path, kind="edge_row",
                           why="D-48 규칙 1", rows=(row,))
                   for row in sorted(head | rear))
        out.extend(Reshape(path=node.path, kind="split", why="D-130",
                           rows=tuple(band))
                   for band in _tree._bands(node))
    return tuple(out)


def check(before: Sequence[refined.Node], result: Result) -> str:
    """σ 가 기록과 맞는지. 어긋나면 사람이 읽는 문자열을 돌려준다.

    명세 §1-3 의 3·4 단계다. 하네스(`04_check/invariants.py`)가 I1′ 의 한
    조각으로 쓴다.
    """
    order = [node.path for node in before]
    got = [node.path for node in result.nodes]
    place: Dict[str, int] = {name: i for i, name in enumerate(order)}

    for move in result.moves:
        if move.id not in place:
            return "기록이 가리키는 노드가 원문에 없다: %s" % move.id
        if place[move.id] != move.before:
            return ("기록의 before 가 틀렸다: %s 기록=%d 실제=%d"
                    % (move.id, move.before, place[move.id]))

    want = sigma(order, result.moves)
    if want == got:
        return ""
    cut = next((i for i in range(min(len(want), len(got)))
                if want[i] != got[i]), min(len(want), len(got)))
    return ("σ 와 실제 순서가 다르다 (%d개 → %d개, 처음 어긋난 자리 %d): "
            "기록대로면 %r 인데 실제는 %r"
            % (len(want), len(got), cut,
               want[cut:cut + 3], got[cut:cut + 3]))
