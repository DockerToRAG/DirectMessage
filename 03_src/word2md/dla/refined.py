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
    box       글상자에서 펼친 블록이면 (닻 문단 경로, 상자 번호) — IR₀ 의
              사실이다 (D-138). 라벨이 아니므로 `attrs` 에 두지 않고 Λ 덤프
              (`pipeline.dump` · `04_check/labels.py`)에 나가지 않는다

## 태그 하나 원칙

한 자리에 태그가 둘이면 IR₁ 파서가 어느 것으로 파싱할지 모른다. 그래서 이
모듈이 **우선순위를 한곳에서 정한다**:

    heading · title  >  caption  >  table  >  quote  >  (DB 의 블록 태그)

앞의 셋은 역할 선언에서 오고 DB 는 구성에서 온다. 역할이 더 구체적이다.

**예외는 하나다 — D-153.** 제목 라벨이 붙은 문단이 캡션 꼴이고 짝이 있으며
그 짝을 다른 캡션이 다투지 않으면 caption 이 heading 을 이긴다. 그 판정도
여기 한 곳(`build` 의 끝)에서 한다.

**묶음도 태그가 아니다** (D-158). 같은 수준 제목 후보 둘을 묶은 자리는 앞
문단에 `join_next`(뒤 문단 경로), 뒤 문단에 `join_prev`(앞 문단 경로)를
싣는다 — 태그는 그대로이고 ℓ 이 두 문단의 글자를 한 줄로 잇는다.

**약함 등급은 태그가 아니다** (D-155). 약한 제목 후보는 DB 가 붙인 블록
태그를 그대로 두고 `attrs` 에 `heading_grade=weak` 를 싣는다 — IR₁ 에서 절을
열지 않고 ℓ 이 굵은 문단으로 낸다. D-153 에서는 제목 라벨과 같이 본다 —
캡션 꼴 · 짝 · 다툼 없음이면 캡션이 이기고 등급은 사라진다.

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

# 약함 등급의 속성 이름 (D-155). ℓ 은 `is_weak` 로 읽는다
WEAK_GRADE = "heading_grade"

# 묶음의 속성 이름 (D-158). 앞 문단에 "뒤 문단과 잇는다"(뒤 문단 경로), 뒤
# 문단에 "앞 문단에 이어졌다"(앞 문단 경로)
JOIN_NEXT = "join_next"
JOIN_PREV = "join_prev"
# 약함의 사유 (D-158) — 빈 절이라 내린 제목은 `heading_why=empty`
WEAK_WHY = "heading_why"


@dataclasses.dataclass(frozen=True)
class Node:
    """정제된 노드 하나. 태그가 정확히 하나다."""

    path: str
    tag: str
    detail: str = ""
    container: str = "body"
    depth: int = 0
    parent: str = ""
    text: str = ""
    target: str = ""
    # 02_docs/spec/ir1_schema.md §5. schema | style | heuristic
    provenance: str = ""
    # 합성한 증거의 개수. 0 기본값 · 1 선언 하나 · 2+ 추론
    evidence: int = 0
    why: str = ""          # 사람이 읽는 근거 문자열
    # `02_docs/spec/ir1_schema.md` §6. 라벨마다 쓰는 열이 다르다.
    # 정렬된 (이름, 값) 쌍이라 결정적이고 비교가 공짜다.
    attrs: Tuple[Tuple[str, str], ...] = ()
    # 글상자에서 펼친 블록이면 `(닻 문단 경로, 상자 번호)`. **IR₀ 의 사실이고
    # 라벨이 아니다** — `origin` · `anchor` · `box`(D-138 · 지시문 1단계가
    # 승인한 IR₀ 상자 번호)를 상자 묶음을 짓는 M(`ir1/tree.py`)으로 나르는
    # 통로다. `text` 와 같은 지위다. 그래서 `attrs` 에 두지 않고 **Λ 덤프
    # (`pipeline.dump` · `04_check/labels.py`)에 나가지 않는다** — 이 필드가
    # 생겨도 Λ 는 그대로다
    box: Tuple[str, ...] = ()


def _boxes(sites: Tuple[Site, ...],
           tsites: Tuple[TableSite, ...]) -> Dict[str, Tuple[str, str]]:
    """글상자에서 펼친 블록 → `(닻 문단 경로, 상자 번호)` (D-138).

    닻은 블록과 **같은 컨테이너** 안의 색인이다 (`parse._boxed`). 상자 표의
    칸 안 문단은 상자 블록이 아니다 — 그 표가 상자 블록이다.
    """
    out: Dict[str, Tuple[str, str]] = {}
    for path, block in ([(s.path, s.para) for s in sites]
                        + [(t.path, t.table) for t in tsites]):
        if getattr(block, "origin", "") != "textbox":
            continue
        container, _ = _place(path)
        out[path] = ("%s[%s]" % (container, block.anchor), block.box)
    return out


def _place(path: str) -> Tuple[str, int]:
    found = _SPLIT.match(path)
    if not found:
        return "", 0
    return found.group(1), int(found.group(2))


def _depth(container: str) -> int:
    """컨테이너 깊이. `body` 0, `body[7].r0c1` 1, 중첩 셀 2 …"""
    return container.count(".r")


# 파트의 출력 순서. 본문이 먼저고 파트는 뒤에 고정 순서로 온다.
_PART_ORDER = ("header", "footer", "footnotes", "endnotes", "comments")


def _sort_key(node) -> Tuple:
    """본문(셀 포함) → 파트. 각 안에서는 경로의 숫자 열로.

    **셀을 본문과 같은 묶음으로 둔다.** `cell` 을 별 순위로 두면 셀 문단이
    본문 문단 전부 뒤로 밀려 읽기 순서가 깨진다 — 실측으로 겪었고
    [I1](../../02_docs/spec/invariants.md#i1)이 잡았다. 셀 경로는 `body` 로
    시작하므로 접두어가 자연히 같은 자리에 둔다.

    숫자만으로 정렬하면 `body[10]` 이 `body[2]` 보다 앞에 온다. 숫자 **열**로
    비교해야 문서 순서가 된다.
    """
    # **`sdt` 도 지운다** (D-57 · F-31). 안 지우면 `body[0]sdt[0]` 의 머리가
    # `bodysdt` 가 되어 `rank 99` 로 떨어지고 **본문 블록 전체 뒤**로 밀린다.
    # 중첩은 `bodysdtsdt` 라 또 뒤로 간다. 지우면 머리가 `body` 가 되고
    # 숫자 열 `(0, 2, 0)` 이 문서 순서를 준다 — `w:sdt` 는 본문 흐름의
    # 투명한 포장이다 (D-56).
    head = re.sub(r"\[\d+\]|\.r\d+c\d+|sdt", "", node.path)
    if head == "body":
        rank = 0
    elif node.container in _PART_ORDER:
        rank = 1 + _PART_ORDER.index(node.container)
    else:
        rank = 99
    return (rank, head,
            tuple(int(x) for x in re.findall(r"\d+", node.path)))


# 블록 태그의 근거 등급. `blocks.py` 가 적은 선언 이름으로 가른다.
_BLOCK_GRADE = {
    "list_item": ("schema", 1),
    "formula": ("schema", 1),
    "artifact": ("schema", 1),
    "chart": ("heuristic", 2),
    "figure": ("heuristic", 2),
    "text": ("", 0),
}


def _grade_block(item) -> Tuple[str, int]:
    return _BLOCK_GRADE.get(item.kind, ("heuristic", 2))


def _head_prov(item) -> str:
    """제목 선언이 원소에서 왔나 스타일에서 왔나."""
    return "schema" if "문단outlineLvl" in (item.evidence or "") else "style"


def build(sites: Tuple[Site, ...], tsites: Tuple[TableSite, ...],
          headings: Tuple[_headings.Label, ...],
          captions: Tuple[_captions.CaptionLabel, ...],
          tables: Tuple[_tables.TableLabel, ...],
          labels: Tuple[_blocks.BlockLabel, ...],
          quotes: Tuple[object, ...] = (),
          over: Tuple[_captions.CaptionLabel, ...] = (),
          weak: Tuple[str, ...] = (),
          joins: Tuple[Tuple[str, str], ...] = (),
          emptied: Tuple[str, ...] = ()) -> Tuple[Node, ...]:
    """태그를 한 열로 합친다. 문서 순서, 태그 하나.

    `over` 는 캡션 꼴 문단의 짝이다 (`captions.over_heading` · D-153).
    `weak` 는 약함 등급의 문단 경로다 (D-155). `joins` 는 묶음의 (앞 문단,
    뒤 문단) 경로다 (D-158). `emptied` 는 빈 절이라 내린 제목의 문단 경로다
    (D-158) — `weak` 에도 든다.
    """
    text_of: Dict[str, str] = {s.path: s.text.strip() for s in sites}
    kind_of: Dict[str, str] = {s.path: s.container for s in sites}
    box_of = _boxes(sites, tsites)
    out: Dict[str, Node] = {}

    def put(path: str, tag: str, detail: str = "", target: str = "",
            why: str = "", provenance: str = "", evidence: int = 0,
            attrs=()) -> None:
        parent, _ = _place(path)
        out[path] = Node(path=path, tag=tag, detail=detail,
                         container=kind_of.get(path, "body"),
                         depth=_depth(parent), parent=parent,
                         text=text_of.get(path, ""), target=target,
                         provenance=provenance, evidence=evidence, why=why,
                         attrs=tuple(sorted(attrs)), box=box_of.get(path, ()))

    # 낮은 우선순위부터 넣어 높은 것이 덮는다 (§2 태그 하나 원칙)
    for item in labels:
        prov, count = _grade_block(item)
        extra = []
        if item.anchored:
            extra.append(("anchored", "1"))
        if item.kind == "list_item":
            extra.append(("lvl", str(item.level)))
            extra.append(("num_id", item.num_id))
            if item.lvl_text:
                extra.append(("lvl_text", item.lvl_text))
        put(item.path, item.kind, item.detail, why=item.evidence,
            provenance=prov, evidence=count, attrs=extra)
    # 인용은 **역할**이다. DB 의 블록 태그를 덮고 캡션·제목에는 덮인다 —
    # 한 문단이 캡션이면서 인용일 수 없고, 캡션 쪽이 더 구체적이다.
    for item in quotes:
        declared = item.source == "declared"
        put(item.path, "quote", "", why=item.evidence,
            provenance="style" if declared else "heuristic",
            evidence=1 if declared else 2)
    for item in tables:
        prov = "schema" if item.source == "structural" else "heuristic"
        # **`unwrap` 을 싣는다** (D-91). `kind` 는 분석용으로 그대로 두고
        # 푸는 결정만 따로 전한다 — Emitter 가 라벨 어휘를 다시 읽지
        # 않게 하는 경계 원칙(D-05)이다
        put(item.path, "table", item.kind, why=item.evidence,
            provenance=prov, evidence=1 if prov == "schema" else 2,
            attrs=(("rows", str(item.rows)), ("cols", str(item.cols))
                   ) + ((("unwrap", "1"),) if item.unwrap else ())
                  + ((("head_src", item.head_src),) if item.head_src
                     else ()))
    for item in captions:
        # D7a 는 스타일 **선언**, D7b 는 글자 **패턴**이다. `source` 가
        # 그것을 가르고, I3 은 `style` 만 보호한다.
        declared = item.source == "declared"
        put(item.path, "caption", item.kind, target=item.target,
            why=item.evidence,
            provenance="style" if declared else "heuristic",
            evidence=item.count,
            attrs=((("number", item.number),) if item.number else ()))
    for item in headings:
        prov = "heuristic" if item.source == "inferred" else _head_prov(item)
        # 문서 제목은 `title` 이다 (D-133 · D-144) — 절을 열지 않는 잎이다
        put(item.path, "title" if item.title else "heading", str(item.level),
            why=item.evidence, provenance=prov,
            evidence=1 if prov != "heuristic" else 2)

    # **약함 등급을 싣는다** (D-155). 태그는 DB 가 붙인 그대로다
    for path in weak:
        node = out.get(path)
        if node is not None:
            out[path] = dataclasses.replace(node, attrs=tuple(sorted(
                node.attrs + ((WEAK_GRADE, _headings.WEAK),))))

    # **D-153 — 캡션이 제목 선언보다 우선한다.** 제목 라벨(선언 · 추론)이
    # 붙은 문단에 캡션 꼴의 짝이 있고 그 그림 · 표를 **다른 캡션이 다투지
    # 않으면** 캡션이다. 다투는 것은 같은 대상을 가리키는 다른 캡션 라벨
    # (D7a · D7b)과 같은 규칙의 다른 후보다 — 모호하면 하지 않는다.
    # 제목을 이기는 자리는 여기 하나다 (I3 의 예외 · `spec/invariants.md`).
    # 약한 제목 후보도 같이 본다 — 캡션이 이기면 등급은 사라진다
    heads = {item.path for item in headings} | set(weak)
    wins = [item for item in over if item.path in heads]
    claims: Dict[str, set] = {}
    for item in tuple(captions) + tuple(wins):
        if item.target:
            claims.setdefault(item.target, set()).add(item.path)
    for item in wins:
        if claims[item.target] != {item.path}:
            continue
        put(item.path, "caption", item.kind, target=item.target,
            why=item.evidence, provenance="heuristic", evidence=item.count,
            attrs=((("number", item.number),) if item.number else ()))

    # **빈 절이라 내린 제목의 사유를 싣는다** (D-158). 약함 등급과 같은
    # 모양이다 — 위에서 캡션이 이겼으면 등급과 함께 사라졌다
    for path in emptied:
        node = out.get(path)
        if node is not None and is_weak(node):
            out[path] = dataclasses.replace(node, attrs=tuple(sorted(
                node.attrs + ((WEAK_WHY, _headings.EMPTY),))))

    # **묶음을 싣는다** (D-158). 태그는 그대로다 — 앞 문단은 제목이거나 약함,
    # 뒤 문단은 DB 의 블록 태그다. 절은 앞 문단이 연다. 둘 가운데 하나가
    # 위에서 캡션이 됐으면 싣지 않는다 — 캡션은 제목 줄에 들지 않는다
    for head, tail in joins:
        first, second = out.get(head), out.get(tail)
        if (first is None or second is None
                or not (first.tag == "heading" or is_weak(first))
                or second.tag == "caption"):
            continue
        out[head] = dataclasses.replace(first, attrs=tuple(sorted(
            first.attrs + ((JOIN_NEXT, tail),))))
        out[tail] = dataclasses.replace(second, attrs=tuple(sorted(
            second.attrs + ((JOIN_PREV, head),))))

    return tuple(sorted(out.values(), key=_sort_key))


def is_weak(node: Node) -> bool:
    """약함 등급의 문단인가 (D-155)."""
    return (WEAK_GRADE, _headings.WEAK) in node.attrs


def missing(nodes: Tuple[Node, ...], sites: Tuple[Site, ...],
            tsites: Tuple[TableSite, ...]) -> Tuple[str, ...]:
    """IR₀ 에 있는데 열에 없는 자리. 비어 있어야 정상이다."""
    have = {n.path for n in nodes}
    want = [s.path for s in sites] + [t.path for t in tsites]
    return tuple(p for p in want if p not in have)
