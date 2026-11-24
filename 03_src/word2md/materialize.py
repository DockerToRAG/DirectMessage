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

import collections
import dataclasses
import re
from typing import Dict, List, Sequence, Tuple

from . import ir0
from .dla import refined
from .dla import stats as _stats

# 셀 경로의 마지막 칸 — `body[75].r2c1` → (`body[75]`, 2, 1)
_CELL = re.compile(r"^(.*)\.r(\d+)c(\d+)$")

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
    # 규칙이 자리를 찾지 못한 곳. 진단으로 간다 — 추측으로 메우지 않는다
    notes: Tuple[str, ...] = ()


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

    **합성 노드를 만들지 않는다.** 맥락은 `attrs` 로 간다 (명세 §1-1).

        추출한 표        origin_number · origin_seq · origin_row · origin_col
        앞 문단          ref_to

    `attrs` 가 (이름, 값) 쌍이므로 `origin` 을 평평하게 펴서 적는다. 덤프에서
    읽기 쉽고 정렬이 결정적이다.
    """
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
        if kind.get(outer) != "data":
            continue                       # 명세는 `data` 만 다룬다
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


def _rowwise(nodes: List[refined.Node]) -> List[refined.Node]:
    """M6 — `key_value` 표에 **한 줄 렌더링 표시**를 싣는다 (D-18).

    풀기만 하면 `문서번호` · `:` · `Tech-2026-12121` 이 **블록 셋**이 되어 키와
    값이 끊긴다. 청킹에서 서로를 잃으므로 한 행을 한 줄로 내야 한다.

    **순서를 바꾸지 않는다** — 표시만 싣는다. 그래서 Move 를 기록하지 않는다.
    행 묶음을 만드는 것은 IR₁(`ir1/tree.py`)이고, 이어 붙이는 것은
    Emitter 다. 여기서는 **어느 표가 그 대상인가**만 말한다.

    `attrs` 로 가는 이유는 경계 원칙(D-05)이다 — Emitter 와 IR₁ 이 DLA 의 라벨
    어휘를 다시 읽지 않게, 판정 결과를 노드에 실어 보낸다.
    """
    out = []
    for node in nodes:
        if node.tag == "table" and node.detail == "key_value":
            out.append(dataclasses.replace(
                node, attrs=tuple(sorted(node.attrs + (("row_join", "1"),)))))
        else:
            out.append(node)
    return out


def _plan(table, roles, heady, reasons=None) -> Dict[str, str]:
    """R1 의 조각 계획. **Materialize 가 맥락을 만들고 Emit 은 그것만 읽는다.**

    규칙은 `02_docs/DECISIONS.md` **D-42** 다. 왼쪽에서 오른쪽으로 한 번에
    정한다 — 자르지 않은 전폭 행은 조각을 **합치므로** "앞 조각" 이 결정에
    따라 자란다. 그래서 뒤에서 앞을 되짚지 않는다.

    싣는 것 다섯.

        r1_cut    문단으로 꺼낼 행 (전폭 · 내용 있음)
        r1_drop   버릴 행 (전폭 · 빈 행)
        r1_keep   표 안에 남기고 **글자를 한 번만** 낼 전폭 행
        r1_head   조각마다 앞에 붙일 머리 행 (물려받기. 빈 칸은 안 붙임)
        r1_line   한 줄로 낼 조각의 번호

    `reasons` 를 주면 `(행, 사유)` 를 담는다. `edge`·`thin`·`own`·`carry`·
    `keep` 다섯이고 **측정용**이다 — 출력에 싣지 않는다.
    """
    body = [i for i, role in enumerate(roles) if role == "body"]

    def live(rows):
        return [i for i in rows if roles[i] == "body"]

    def own_head(rows):
        count = 0
        for i in live(rows):
            if heady[i]:
                count += 1
            else:
                break
        return count

    def _mode(got):
        if not got:
            return None
        best = max(collections.Counter(got).values())
        for value in got:                      # 동점은 먼저 나온 것
            if got.count(value) == best:
                return value
        return None

    def tau(rows, skip=0):
        """조각의 **본문 셀 수 서명.**

        본문이 없으면 **머리 행의 셀 수**로 비교한다 (A-3). 그러지 않으면
        머리만 있는 조각의 τ 가 `None` 이 되어 "다르다" 로 떨어지고, 구조가
        같은 행이 표 밖으로 풀린다.
        """
        want = live(rows)
        got = _mode([len(table.rows[i].cells) for i in want[skip:]])
        if got is not None:
            return got
        return _mode([len(table.rows[i].cells) for i in want[:skip]])

    marks = [i for i, role in enumerate(roles) if role in ("full", "void")]
    first_body = body[0] if body else len(roles)
    last_body = body[-1] if body else -1

    def head_rows(rows):
        return live(rows)[:own_head(rows)]

    cut, drop, keep, heads, lines = [], [], [], [], []
    current: List[int] = []
    # `prepend` — Emit 이 **앞에 붙일** 행. 물려받았을 때만 비지 않는다
    # (자기 머리는 이미 조각 안에 있다).
    prepend: List[int] = []

    def context():
        """지금 조각의 **실효 머리.** 물려받은 것이 있으면 그것, 없으면
        자기 머리다.

        상태로 들고 다니지 않는다 — 들고 다녔더니 **첫 조각의 머리가 한
        번도 들어가지 않아** `carry` 가 코퍼스 전체에서 0 건이었다. 조각은
        결정을 하면서 자라므로 그때그때 세는 것이 맞다.
        """
        return list(prepend) if prepend else head_rows(current)

    seen_tau: List[object] = [None]        # 직전에 낸 조각의 τ

    def flush():
        if not current:
            return
        heads.append(",".join(str(i) for i in prepend))
        here = tau(current, len(context()))
        # **한 줄로 내는 조건 셋** (A-3 규칙 3). 앞 조각과 셀 구조가 같은
        # 행은 표 밖으로 풀지 않는다 — 물려받은 머리가 있으면 표로 낸다
        if len(live(current)) == 1 and not prepend \
                and here != seen_tau[0]:
            lines.append(len(heads) - 1)
        seen_tau[0] = here
        current.clear()

    for index, role in enumerate(roles):
        if role not in ("full", "void"):
            current.append(index)
            continue
        following = [i for i in marks if i > index]
        stop = following[0] if following else len(roles)
        after = list(range(index + 1, stop))

        ctx = context()
        before = tau(current, len(ctx))
        if index < first_body or index > last_body:
            take = "edge"                                   # 규칙 1
        elif role == "void":
            # **빈 행은 뒤 조각에 자기 머리가 있을 때만 자른다** (A-3 규칙 1).
            # 그 밖에는 표 안의 빈 행으로 둔다 — 버리지도 않는다
            take = "own" if own_head(after) else ""
        elif own_head(after):
            take = "own"                                    # A-3 규칙 2 own
        elif ctx and tau(after) is not None \
                and tau(after) == before:
            take = "carry"                                  # A-3 규칙 2 carry
        elif len(live(after)) <= 1 and tau(after) != before:
            take = "thin"                                   # A-3 규칙 2 thin
        else:
            take = ""

        if reasons is not None:
            reasons.append((index, take or "keep"))
        if not take:
            keep.append(index)                              # 규칙 3
            current.append(index)
            continue
        inherit = list(ctx) if take == "carry" else []
        flush()
        (drop if role == "void" else cut).append(index)
        prepend = inherit
    flush()

    out = {}
    if cut:
        out["r1_cut"] = ",".join(str(i) for i in cut)
    if drop:
        out["r1_drop"] = ",".join(str(i) for i in drop)
    if keep:
        out["r1_keep"] = ",".join(str(i) for i in keep)
    if any(heads):
        out["r1_head"] = "|".join(heads)
    if lines:
        out["r1_line"] = ",".join(str(i) for i in lines)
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
        roles = tuple(getattr(label, "roles", ()) or ())
        if table is None or len(roles) != len(table.rows):
            continue
        if not any(role in ("full", "void") for role in roles):
            continue
        heady = [_stats.heady_row(row) for row in table.rows]
        got = _plan(table, roles, heady)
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
        previous = max(previous, label.span[1])
    out = []
    for node in nodes:
        extra = opens.get(node.path)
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
    return Result(nodes=tuple(final), moves=moves, notes=tuple(notes))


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
