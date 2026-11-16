# -*- coding: utf-8 -*-
"""Materialize — **구조를 바꾸는 유일한 층.**

명세: `02_docs/spec/materialize.md`.

```
IR₀  →  DLA(라벨)  →  IR₁(평면)  →  **여기**  →  트리  →  Emitter
```

## 선언적 배치

이동을 차례로 적용하지 않는다. **최종 순서를 먼저 계산하고** σ 를 원문 순서와
최종 순서의 차이에서 도출한다. 차례로 적용하면 앞 이동이 뒤 이동의 기준점을
바꿔 **규칙 순서가 결과를 바꾼다.**

인접과 정위치 판정은 **원문 순서** 기준이다.

## 합성 노드를 만들지 않는다

IR₀ 에 없는 노드를 만들면 I2 의 `IR₀ 에 없는 경로` 와 I4 의 추적성이 동시에
걸린다. 필요한 것은 노드가 아니라 **맥락**이고, 맥락은 `attrs` 로 간다
(명세 §1-1 attrs 경계 원칙).

## 지금은 항등이다

단계 1 은 **규칙 없이 기록과 검사만** 둔다. σ 가 항등이므로 I1′ 은 현재 I1 과
같은 것을 본다. 규칙을 넣기 전에 기록과 검사를 먼저 두는 이유: 기록 없이
이동을 넣으면 **틀린 이동을 볼 수단이 없는 상태**로 구조를 바꾸게 된다 —
묶음이 읽기 순서를 바꾼 결함 2 건이 그렇게 숨어 있었다.
"""

from __future__ import annotations

import dataclasses
from typing import Dict, List, Sequence, Tuple

from .dla import refined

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


@dataclasses.dataclass(frozen=True)
class Result:
    """Materialize 의 산출물. **순서와 그 순서를 설명하는 기록.**"""

    nodes: Tuple[refined.Node, ...] = ()
    moves: Tuple[Move, ...] = ()


def sigma(order: Sequence[str], moves: Sequence[Move]) -> List[str]:
    """기록으로 σ 를 **재구성**한다. 명세 §1-3 의 1·2 단계다.

    기록된 id 를 `after` 자리에 놓고, 움직이지 않은 것을 남은 자리에 원문
    상대 순서로 채운다. 이것이 실제 최종 순서와 달라야 할 이유가 없고,
    다르면 **기록되지 않은 순서 변화**다.
    """
    moved = {move.id: move for move in moves}
    slots: List[str] = [""] * len(order)
    for move in moves:
        if 0 <= move.after < len(slots):
            slots[move.after] = move.id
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
    """M3 — 떠 있는 그림을 **글자 뒤**로. `attrs.anchor` 에 적는다.

    IR₀ 는 `[Drawing, Run]` 순이고 정답지는 **글자 먼저, 그림 뒤**다
    (`L2_complex_spec.golden.md:171–173`). 그런데 둘이 **한 문단 안**에 있어서
    노드 사이의 자리가 바뀌지 않는다 — 바뀌는 것은 문단 안의 순서다.

    ## 왜 노드를 쪼개지 않는가

    쪼개면 IR₀ 에 없는 노드가 생기고 I2 의 `IR₀ 에 없는 경로` 와 I4 의
    추적성이 동시에 걸린다 (명세 §1-1). 필요한 것은 노드가 아니라 **맥락**이고,
    맥락은 `attrs` 로 간다. Emitter 는 자기 노드의 `attrs` 만 읽어 두 블록으로
    낸다.

    ## Q4 — 대상이 쪼개지면 종류가 맞는 쪽을 따라간다

    `body[65]` 는 `body[64]` 를 대상으로 하는 **그림** 캡션이다. 그림이 문단
    **끝**에 오므로 바로 뒤의 캡션이 그림과 붙는다. `after_text` 가 Q4 를
    만족시키는 유일한 선택이다 — 그림을 앞에 두면 글자가 캡션과 그림 사이에
    끼어 캡션이 글자에 붙는다.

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


def apply(nodes: Tuple[refined.Node, ...],
          tables: Sequence[object] = ()) -> Result:
    """평면 열을 배치한다. **선언적이다** — 최종 순서를 먼저 계산한다.

    σ 는 원문 순서와 최종 순서의 차이에서 도출한다. 기록하는 것은 **규칙이
    자리를 정한 노드**이고, 그 때문에 밀려난 노드는 적지 않는다 — σ 재구성이
    움직이지 않은 노드를 원문 상대 순서로 채우므로 자동으로 맞는다.

    그래서 기록은 `before == after` 일 수 있다. "규칙이 여기 놓았고 자리는
    그대로" 라는 뜻이다. 규칙이 바뀌면 움직일 자리이므로 적어 둔다.
    """
    del tables                      # M4 에서 쓴다
    pairs = _pairs(nodes)
    moved: List[str] = []
    final = _arrange(nodes, pairs, moved)
    anchored: List[str] = []
    final = _anchor(final, anchored)

    first = {node.path: index for index, node in enumerate(nodes)}
    last = {node.path: index for index, node in enumerate(final)}
    record = ([(path, "caption_of") for path in moved]
              + [(path, "anchor") for path in anchored])
    moves = tuple(Move(id=path, before=first[path], after=last[path],
                       reason=reason)
                  for path, reason in sorted(record,
                                             key=lambda x: (last[x[0]], x[1])))
    return Result(nodes=tuple(final), moves=moves)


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
