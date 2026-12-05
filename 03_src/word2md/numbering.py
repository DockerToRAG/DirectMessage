# -*- coding: utf-8 -*-
"""`numbering.xml` 조회.

**조회만 한다. 판단하지 않는다.** `decimal` 과 `'%1.'` 을 돌려줄 뿐, 그것을
`1. ` 로 쓸지 `- ` 로 쓸지는 뒤 단계가 정한다.

## 왜 필요한가

**번호 글자가 본문에 없다.** 실측: 다섯 문서의 목록 문단 전부 `w:t` 에 번호가
없고 워드가 이 파일을 보고 그려낸다. 문단은 `numPr` 로 `numId` 와 `ilvl` 만
가리킨다. 그래서 이 파일을 안 읽으면 **불릿인지 번호인지 알 수 없다.**

`L1_naive_spec.docx` 실측:

    numId 1 → ● ○ ■          수준별 불릿 3단
    numId 2 → •
    numId 3 → –
    numId 4 → decimal '%1.'   →  1.  2.  3.
    numId 5 → decimal '[%1]'  →  [1] [2] [3]

같은 `decimal` 인데 `lvlText` 가 달라 출력이 `1.` 과 `[1]` 로 갈린다. 서식만
보면 안 되고 `lvlText` 를 함께 봐야 한다.

## 간접 참조는 두 겹이고, 세 번째 겹은 이 코퍼스에 없다

    w:num/@w:numId → w:num/w:abstractNumId/@w:val → w:abstractNum/w:lvl[ilvl]

`w:numStyleLink`·`w:styleLink`(스타일을 거치는 세 번째 겹)는 **다섯 문서 전부
0 건**이다. 그래서 따라가지 않는다 — 만나면 `Level()` 을 돌려주고 호출자가
`known` 으로 모름을 구별한다. 쓰이지 않는 분기를 미리 넣지 않는다.

`w:lvlOverride` 는 `L1_naive_spec` 에 5 건 있는데 전부 `w:startOverride` 뿐이고
`w:lvl` 을 갈아끼우지 않는다. 그래도 둘 다 받는다 — 전자는 시작 번호만, 후자는
수준 정의 전체를 덮는다.

## 쓰는 쪽의 주의

이 값은 **참조와 예비 추론용**이다. 선언이 있다는 것이 출력이 그대로 된다는
뜻은 아니다 — 손으로 번호를 적은 문단은 `numPr` 이 아예 없으므로 여기에 안
걸리고, 반대로 `numPr` 이 있어도 `lvlText` 가 `'%1.%2.'` 처럼 상위 수준을
참조하면 그 수준의 번호를 알아야 글자를 만들 수 있다.
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import Dict, Optional, Tuple

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


@dataclasses.dataclass(frozen=True)
class Level:
    """목록 한 수준의 선언. `known` 이 거짓이면 아무것도 찾지 못한 것이다."""

    fmt: str = ""                  # w:numFmt    bullet | decimal | upperRoman …
    text: str = ""                 # w:lvlText   '%1.' | '●' | '[%1]'
    start: Optional[int] = None    # w:start 또는 w:startOverride 의 **실효값**
    # `w:startOverride` 선언 **그 자체**다. `None` 은 그 수준에 선언이
    # 없었다는 뜻이고, 값이 있으면 "여기서 그 값으로 다시 시작" 이 선언됐다는
    # 뜻이다. `start` 와 값이 같아도 뜻이 다르므로 따로 둔다 — `start` 만
    # 보면 "원래 그 수부터" 와 구별할 수 없다. **전사이고 해석이 아니다**
    start_override: Optional[int] = None   # w:startOverride
    # 아래 넷은 **전사다.** 전에는 읽지도 않았다 (N-0) — 번호 글자를
    # 만들려면 셋 다 필요하다 (S-1)
    restart: Optional[int] = None  # w:lvlRestart  0 이면 다시 시작하지 않는다
    legal: bool = False            # w:isLgl       켜지면 자리표시를 십진수로
    suffix: str = "tab"            # w:suff        tab | space | nothing
    style: str = ""                # w:pStyle      이 수준이 묶인 스타일

    @property
    def known(self) -> bool:
        return bool(self.fmt or self.text)

    @property
    def bullet(self) -> bool:
        """불릿인가. `fmt` 가 선언을 그대로 옮긴 것이므로 판정이 아니다."""
        return self.fmt == "bullet"


def _val(node: Optional[ET.Element], name: str = "val") -> str:
    return node.get(W + name, "") if node is not None else ""


def _int(text: str) -> Optional[int]:
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def _level(node: ET.Element) -> Level:
    """`w:lvl` 하나를 읽는다. **해석하지 않는다.**"""
    suff = node.find(W + "suff")
    return Level(fmt=_val(node.find(W + "numFmt")),
                 text=_val(node.find(W + "lvlText")),
                 start=_int(_val(node.find(W + "start"))),
                 restart=_int(_val(node.find(W + "lvlRestart"))),
                 legal=node.find(W + "isLgl") is not None,
                 suffix=(_val(suff) or "tab") if suff is not None else "tab",
                 style=_val(node.find(W + "pStyle")))


class Numbering:
    """`numbering.xml` 하나를 담고 `numId`·`ilvl` 로 조회한다."""

    def __init__(self, data: Optional[bytes]) -> None:
        # abstractNumId → ilvl → Level
        self._abstract: Dict[str, Dict[int, Level]] = {}
        # numId → (abstractNumId, {ilvl: Level})   뒤쪽이 lvlOverride
        self._num: Dict[str, Tuple[str, Dict[int, Level]]] = {}
        # abstractNumId → w:numStyleLink 의 styleId. **세 번째 간접 참조**다.
        # 전에는 "코퍼스 0건" 이라며 따라가지 않았는데 외부에서 실재한다
        # (N-1: numStyleLink 11개·4문서). 실측으로 겪었다 —
        # `pc_productivity_vol3` 의 164문단이 여기 걸려 번호가 비었다
        self._link: Dict[str, str] = {}
        if not data:
            return
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return

        for node in root.findall(W + "abstractNum"):
            ident = node.get(W + "abstractNumId", "")
            levels: Dict[int, Level] = {}
            for lvl in node.findall(W + "lvl"):
                index = _int(lvl.get(W + "ilvl", ""))
                if index is not None:
                    levels[index] = _level(lvl)
            self._abstract[ident] = levels
            link = node.find(W + "numStyleLink")
            if link is not None:
                self._link[ident] = _val(link)

        for node in root.findall(W + "num"):
            ident = node.get(W + "numId", "")
            abstract = _val(node.find(W + "abstractNumId"))
            over: Dict[int, Level] = {}
            for item in node.findall(W + "lvlOverride"):
                index = _int(item.get(W + "ilvl", ""))
                if index is None:
                    continue
                lvl = item.find(W + "lvl")
                if lvl is not None:
                    over[index] = _level(lvl)          # 수준 정의를 덮는다
                else:
                    start = _int(_val(item.find(W + "startOverride")))
                    if start is not None:
                        # 실효값과 **선언됐다는 사실**을 함께 둔다
                        over[index] = Level(start=start,
                                            start_override=start)
            self._num[ident] = (abstract, over)

    def link_of(self, num_id: str) -> str:
        """`numId` 가 닿는 `w:numStyleLink` 의 `styleId`. 없으면 빈 값.

        **따라가지는 않는다** — 그 스타일이 어느 `numId` 를 가리키는지는
        `styles.xml` 을 아는 쪽(`parse`)이 푼다. 조회 모듈은 둘을 함께
        알지 않는다.
        """
        found = self._num.get(num_id)
        if found is None:
            return ""
        return self._link.get(found[0], "")

    def ids(self):
        """선언된 `numId` 전부. **정렬은 부르는 쪽이 한다.**"""
        return tuple(self._num)

    def abstract(self, num_id: str) -> str:
        """`numId` 가 참조하는 `abstractNumId`. **조회만 한다.**

        목록 경계를 여기서 정하지 않는다 — 경계는 `numId` 다
        (`recursion_contract.md` §5-1). 이 값이 필요한 곳은 두 규칙의 판정이
        갈리는 자리를 **보이게 하는 진단** 하나뿐이다 (§6 D4).
        """
        found = self._num.get(num_id)
        return found[0] if found else ""

    def levels(self, num_id: str):
        """`numId` 가 가리키는 **모든 수준**. `{ilvl: Level}` 이다.

        `%1.%2.` 를 풀려면 자기 수준만으로는 안 된다 — 앞 수준의
        `numFmt` 를 알아야 한다. 그래서 통째로 낸다.
        """
        found = self._num.get(num_id)
        if found is None:
            return {}
        abstract, over = found
        base = dict(self._abstract.get(abstract, {}))
        for index, patch in over.items():
            if patch.fmt or patch.text:
                base[index] = patch
            elif index in base:
                base[index] = dataclasses.replace(
                    base[index], start=patch.start,
                    start_override=patch.start_override)
            else:
                base[index] = patch
        return base

    def level(self, num_id: str, index: int = 0) -> Level:
        """가장 가까운 선언이 이긴다 — `lvlOverride` → `abstractNum`."""
        found = self._num.get(num_id)
        if found is None:
            return Level()
        abstract, over = found
        base = self._abstract.get(abstract, {}).get(index, Level())
        patch = over.get(index)
        if patch is None:
            return base
        if patch.fmt or patch.text:
            return patch                               # 전체를 덮었다
        return dataclasses.replace(base, start=patch.start,
                                   start_override=patch.start_override)
