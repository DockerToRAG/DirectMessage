# -*- coding: utf-8 -*-
"""ℓ — IR₁ 트리를 IR₂ 로 내린다 (D-122 · 회의록 §7-4·§7-5).

**GFM 이 무엇을 담을 수 있는가에 관한 결정은 여기서** 한다. E
(`emit._write`)는 판단 없이 찍기만 한다.

## 지금 걸음 (Q-90a) — 골격

여기서 직접 내리는 것은 셋이다.

```text
머리글        Front
각주 정의      FootnoteDef — 쓴 절의 끝, 절 밖에서 쓰였으면 문서 끝
절            펼친다 — IR₂ 에는 절 노드가 없다
```

그 밖의 블록은 **`emit` 의 블록 함수(`_group`·`_paragraph`)를 빌려** 그
문자열을 `ir2.Unlowered` 로 감싼다. 빌림은 표까지 내리면(Q-90c) 없어진다.
빌린 함수 **안**에서 그리는 절(표·목록 안의 절)은 그 함수가 각주 정의까지
문자열로 낸다 — 그 몫도 그 함수와 함께 내려온다.

## 순서가 출력의 일부다

`_Pen.image` 는 그림 이름(`img001…`)을 **부른 순서로** 매기고, 각주 정의는
`_Pen.pending` 을 **부른 자리**에서 나온다. 그래서 `render` 가 걷던 순서를
그대로 걷는다 — 루트의 member 를 차례로, 절 안에서는 member 를 차례로 걸은
뒤 그 절의 각주를 낸다. 순서를 바꾸면 이름과 번호가 바뀐다.

## 빌린 함수는 모듈 속성으로 부른다

`emit._group(…)` 꼴로 부르고 이름을 따로 가져오지 않는다. 측정 도구 여럿이
`emit._group`·`emit._paragraph` 를 바꿔 끼워 출력을 엿본다
(`05_external/tools/f21_dup.py` 등). 이름을 가져오면 여기서 부른 몫이 그
도구를 비켜 간다.
"""

from __future__ import annotations

from typing import List

from . import emit, ir0, ir2
from .ir1 import tree


def lower(doc: ir0.Document, result, pen: emit._Pen) -> ir2.Document:
    """IR₁ 트리(`result.tree`)를 IR₂ 문서로. **`render` 가 걷던 순서 그대로.**

    `pen` 은 블록 함수가 세는 상태(그림 이름 · 쓰인 각주 · 접힌 제목)다.
    부르는 쪽이 만들어 넘기고, 걷고 난 뒤 그 상태를 읽는다.
    """
    blocks: List[ir2.Block] = []
    for member in result.tree.members:
        if isinstance(member, tree.Group) and member.kind == "part":
            continue               # 머리말·꼬리말·각주는 내보내지 않는다
        blocks.extend(_member(member, pen))
    # 절에 담기지 못한 각주(절 밖에서 쓰인 것)는 문서 끝에 둔다
    blocks.extend(_notes(pen))
    return ir2.Document(front=_front(doc, result.nodes),
                        blocks=tuple(blocks))


def _member(item, pen: emit._Pen) -> List[ir2.Block]:
    """member 하나. 절은 펼치고, 나머지는 블록 함수를 빌린다."""
    if isinstance(item, tree.Group) and item.kind == "section":
        out: List[ir2.Block] = []
        for one in item.members:
            out.extend(_member(one, pen))
        # **각주 정의는 그 각주를 쓴 절의 끝에 둔다.** 문서 끝에 모으면
        # 참조와 멀어져 청킹에서 끊긴다 (`emit._group` 의 같은 규칙)
        return out + _notes(pen)
    if isinstance(item, tree.Group):
        return [ir2.Unlowered(text=text, src=item.head)
                for text in emit._group(item, pen)]
    return [ir2.Unlowered(text=text, src=item.path)
            for text in emit._paragraph(item, pen)]


def _notes(pen: emit._Pen) -> List[ir2.FootnoteDef]:
    """아직 정의를 내지 않은 각주를 **쓰인 순서로**. 부른 자리가 그 자리다."""
    out: List[ir2.FootnoteDef] = []
    for ident in pen.pending():
        show, body = pen.footnotes.get(ident, ("", ""))
        if body:
            out.append(ir2.FootnoteDef(label=show, text=body))
    return out


def _front(doc: ir0.Document, nodes) -> ir2.Front:
    """머리글 — 원본 파일 이름과 문서 제목.

    제목은 문서 속성(`core/title`)이 먼저고, 없으면 글자가 있는 첫 제목이다.
    """
    title = ""
    prop = doc.props.get("core/title")
    if prop is not None:
        title = prop.get("value", "").strip()
    if not title:
        title = next((n.text.strip() for n in nodes
                      if n.tag == "heading" and n.text.strip()), "")
    return ir2.Front(source_file=doc.source, doc_title=title)
