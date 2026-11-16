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


def apply(nodes: Tuple[refined.Node, ...],
          tables: Sequence[object] = ()) -> Result:
    """평면 열을 배치한다. **단계 1 은 항등이다.**

    규칙이 들어오면 여기서 최종 순서를 계산하고 `Move` 를 적는다. 지금은
    아무것도 옮기지 않으므로 기록도 비어 있다.
    """
    del tables                      # 규칙이 들어올 때 쓴다
    return Result(nodes=tuple(nodes), moves=())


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
