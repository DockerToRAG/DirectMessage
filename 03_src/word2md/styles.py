# -*- coding: utf-8 -*-
"""`styles.xml` 조회.

**조회만 한다. 판단하지 않는다.** `heading 2` 라는 이름을 돌려줄 뿐, 그것이
헤딩인지는 뒤 단계가 정한다.

## 왜 필요한가

`document.xml` 에는 `styleId` 밖에 없고, 그 ID 는 문서마다 흩어진다. 실측:

    w:name 'heading 1'       →  styleId  '1' · '10' · 'Heading1'
    w:name 'heading 2'       →  styleId  '11' · '2' · 'Heading2'
    w:name 'caption'         →  styleId  '40' · 'Caption'
    w:name 'list paragraph'  →  styleId  '50' · 'ListParagraph' · 'a0'

반대 방향(같은 ID 가 문서마다 다른 뜻)은 **0건**이다. 그래서 `styleId` 를
분기 조건으로 쓰면 문서마다 깨지고, `w:name` 으로만 판단해야 한다.

## 건지는 것은 셋뿐이다

다섯 문서를 전수 조사한 결과, 스타일에만 있고 문단에는 없는 정보는 셋이다.

    w:name        역할 판정의 주 근거. 대체 불가
    outlineLvl    비표준 이름의 유일한 근거. 실측: L1_spec02 의 `세부항목`
    keepNext      캡션·헤딩 보조 단서. 12건 전부 스타일에만 있다

`b`·`color`·`spacing` 은 **문단이 직접 선언하는 것과 겹친다** — 실문서
`sample` 은 `rPr/sz` 44건을 문단에 직접 쓴다. 그래서 그 셋은 합성하지 않는다.
필요한 단계가 생기면 그때 한다.

**`sz`·`b`·`spacing/before` 를 합성한다.** 소비자가 생겼기 때문이다 — `dla/stats.py` 의
`size_tiers` 가 다섯 문서 전부 빈 튜플이었고, 원인이 이 합성의 부재였다.
합성 뒤 실측:

    L1_naive_spec    tiers=()  →  (40,0) (30,1) (25,2) (22,3)
    L1_spec02        tiers=()  →  (36,0) (28,1) (24,2)
    L2_complex_spec  tiers=()  →  (36,0) (28,1) (24,2) (22,3)
    L2_math_spec     tiers=()  →  (36,0) (28,1)
    sample           tiers=()  →  변화 없음 (docDefaults 가 없다)

`L1_naive_spec` 에서 합성 크기가 정답 수준과 **1:1** 이다 — 40→h1 · 30→h2 ·
25→h3 · 22→h4. `w:name` 과 무관한 두 번째 수준 경로다.

## basedOn 체인은 얕고 자주 끊긴다

    L1_naive_spec    16개 스타일이 'Normal'·'DefaultParagraphFont' 를 가리킴 → 전부 끊김
    L1_spec02        7개가 'a' 를 가리킴 → 끊김
    L2_complex_spec  7개가 'a' 를 가리킴 → 끊김
    L2_math_spec     7개가 'a' 를 가리킴 → 끊김
    sample           끊김 0건

**다섯 중 넷에서 한 칸 만에 끊긴다.** 끊기면 `docDefaults` 로 떨어뜨리고,
끊겼다는 사실을 `broken` 으로 남긴다 — 기존 엔진 3종이 구조 0점을 받은
자리이고, 표시가 없으면 다음 사람도 조용히 같은 데서 넘어진다.
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import Dict, Optional

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

_MAX_CHAIN = 16        # 순환 선언 방어. 실측 최대 깊이는 4


# **`w:val` 이 없으면 켬이다** — OOXML 의 on/off 속성 규약이다
# (ECMA-376 §17.17.4 `ST_OnOff`). 글자로 적는다
_OFF = ("0", "false", "off")


def _toggle(node) -> Optional[bool]:
    """on/off 원소를 `참 · 거짓 · 선언 없음` 셋으로.

    원소가 없으면 `None`(선언 없음)이다. **`False` 와 섞으면 안 된다** —
    스타일이 `w:val="0"` 으로 끈 것과 아무 말도 하지 않은 것은 사슬에서
    다르게 움직인다 (실측 끔 3건).
    """
    if node is None:
        return None
    return node.get(W + "val", "") not in _OFF


@dataclasses.dataclass(frozen=True)
class Style:
    ident: str = ""
    name: str = ""
    # **이 스타일이 직접 선언한 `w:name`.** `name` 은 `basedOn` 사슬에서
    # 물려받을 수 있다 (`name = name or parent.name`). 목차 판정처럼
    # "자신의 이름만" 을 묻는 규칙이 있어 따로 담는다 (F8-2)
    own: str = ""
    based: str = ""
    outline: Optional[int] = None
    keep_next: bool = False
    # **스타일이 거는 쪽 나눔** (PG-1 K · D-86). `w:pPr/w:pageBreakBefore`
    # 다. `keep_next` 처럼 `bool` 로 두지 않고 **`Optional`** 인 이유는
    # 스타일이 `w:val="0"` 으로 **끌 수** 있어서다 — 실측 켬 35 · 끔 3 이고,
    # `False` 와 "선언 없음" 을 섞으면 끈 선언이 사슬에서 사라진다
    page_break_before: Optional[bool] = None
    size: Optional[int] = None  # w:rPr/w:sz (half-point). 없으면 docDefaults
    bold: Optional[bool] = None   # w:rPr/w:b
    space_before: Optional[int] = None   # w:pPr/w:spacing/@w:before (twip)
    # **문단 서식 선언** (D-157 · 높이 추정기). `space_before` 와 같은 꼴로
    # 사슬에서 합성한다. 줄 간격은 `line` 과 그 층의 `lineRule` 을 **한 짝**으로
    # 물려받는다 — 자식이 `line` 만 적었으면 그 줄은 자식의 것(규약상 `auto`)
    # 이고 부모의 `lineRule` 을 가져오지 않는다
    space_after: Optional[int] = None    # w:pPr/w:spacing/@w:after
    line: Optional[int] = None           # w:pPr/w:spacing/@w:line
    line_rule: str = ""                  # 그 `line` 을 선언한 층의 @w:lineRule
    ind_left: Optional[int] = None       # w:pPr/w:ind/@w:left (없으면 @w:start)
    ind_right: Optional[int] = None      # w:pPr/w:ind/@w:right (없으면 @w:end)
    ind_first_line: Optional[int] = None  # w:pPr/w:ind/@w:firstLine
    ind_hanging: Optional[int] = None    # w:pPr/w:ind/@w:hanging
    # **스타일이 거는 자동 번호** (S-1 · 사용자 승인 2026-12-01).
    # `w:pPr/w:numPr` 이다. 문단이 직접 선언하지 않아도 스타일 사슬에서
    # 올 수 있고, 실측으로 그 꼴이 우리 코퍼스 389문단 · 받은 공개 문서
    # 1,534문단이다 (N-1). 전에는 아예 읽지 않아 보이지 않았다 (N-0)
    num_id: Optional[str] = None         # w:numPr/w:numId
    num_ilvl: Optional[int] = None       # w:numPr/w:ilvl
    broken: bool = False       # basedOn 이 가리키는 스타일이 없다


# `Style` 의 문단 서식 필드 (D-157) — `resolve` 가 사슬에서 물려받는다
_FORMAT = ("space_after", "line", "line_rule", "ind_left", "ind_right",
           "ind_first_line", "ind_hanging")


def _toggle_attr(value: Optional[str]) -> bool:
    """on/off **속성**(`w:default`)의 값. 속성이 없으면 끔이다."""
    return value is not None and value not in _OFF


def _num(node: ET.Element):
    """스타일이 **직접** 선언한 `w:numPr`. `(numId, ilvl)` 이다.

    **조회만 한다.** 이 값이 곧 그 문단의 번호라는 뜻이 아니다 — 문단이
    직접 선언한 `numPr` 이 있으면 그쪽이 이긴다. 합성은 패스가 한다
    (reader 정책 금지 · AGENTS §4).
    """
    found = node.find(W + "pPr/" + W + "numPr")
    if found is None:
        return None, None
    one = found.find(W + "numId")
    two = found.find(W + "ilvl")
    return (one.get(W + "val") if one is not None else None,
            _int(two.get(W + "val")) if two is not None else None)


def _bold(node: ET.Element) -> Optional[bool]:
    """스타일이 **직접** 선언한 굵게. `val="0"`·`"false"` 는 끈 것이다."""
    found = node.find(W + "rPr/" + W + "b")
    if found is None:
        return None
    return found.get(W + "val") not in ("0", "false")


def _before(node: ET.Element) -> Optional[str]:
    """스타일이 직접 선언한 문단 앞 간격."""
    found = node.find(W + "pPr/" + W + "spacing")
    return found.get(W + "before") if found is not None else None


def spacing(ppr: Optional[ET.Element]):
    """`w:pPr` 하나가 **직접** 선언한 `(before, after, line, lineRule)` (D-157).

    정수로 읽히지 않는 값은 선언이 없는 것으로 본다 — 사슬에서 다음 층이
    말한다. `lineRule` 은 `line` 이 읽힐 때만 낸다(한 짝이다).
    """
    found = ppr.find(W + "spacing") if ppr is not None else None
    if found is None:
        return None, None, None, ""
    line = _int(found.get(W + "line"))
    rule = (found.get(W + "lineRule") or "") if line is not None else ""
    return (_int(found.get(W + "before")), _int(found.get(W + "after")), line,
            rule)


def indent(ind: Optional[ET.Element]):
    """`w:ind` 하나의 `(left, right, firstLine, hanging)` (D-157).

    `left` 가 없거나 읽히지 않으면 같은 원소의 `start`, `right` 는 `end` 다 —
    ECMA-376 판마다 이름이 다르고 뜻은 같다.
    """
    if ind is None:
        return None, None, None, None
    left = _int(ind.get(W + "left"))
    if left is None:
        left = _int(ind.get(W + "start"))
    right = _int(ind.get(W + "right"))
    if right is None:
        right = _int(ind.get(W + "end"))
    return (left, right, _int(ind.get(W + "firstLine")),
            _int(ind.get(W + "hanging")))


def _format(ppr: Optional[ET.Element]) -> dict:
    """`w:pPr` 하나의 서식 선언을 `Style` 의 필드 이름으로 (D-157)."""
    _, after, line, rule = spacing(ppr)
    left, right, first, hanging = indent(
        ppr.find(W + "ind") if ppr is not None else None)
    return {"space_after": after, "line": line, "line_rule": rule,
            "ind_left": left, "ind_right": right, "ind_first_line": first,
            "ind_hanging": hanging}


def _sz(node: ET.Element) -> Optional[str]:
    """스타일이 **직접** 선언한 글자 크기.

    실측: 제목 스타일이 `sz` 를 직접 적는다 (`L1_naive_spec` 의 `Title` 40 ·
    `Heading1` 30 · `Heading2` 25 · `Heading3` 22). 그래서 `basedOn` 체인이
    다섯 중 넷에서 끊겨도 크기는 풀린다.
    """
    found = node.find(W + "rPr/" + W + "sz")
    return found.get(W + "val") if found is not None else None


def _int(text: Optional[str]) -> Optional[int]:
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


class Styles:
    """`styles.xml` 한 벌. `resolve` 로 체인을 한 번만 걷는다."""

    def __init__(self, data: Optional[bytes]) -> None:
        self._raw: Dict[str, Style] = {}
        self._cache: Dict[str, Style] = {}
        # **표 스타일의 테두리 선언** (D-90). `(ident, based, 노드)` 를
        # 선언 순서로 담는다 — `parse` 가 `Prop` 으로 전사한다. 사슬을
        # 여기서 걷지 않는 이유는 그 순서가 정책이기 때문이다
        self.table_nodes: list = []
        self.default_size: Optional[int] = None   # docDefaults 의 w:sz
        # `docDefaults/pPrDefault/pPr` 의 간격 · 들여쓰기 (D-157). 이름 없는
        # 스타일 하나로 담는다 — 서식 필드만 채운다
        self.defaults = Style()
        # **기본 문단 · 표 스타일**(`w:default` 가 켜진 **첫** 스타일)의
        # `styleId` (D-157). 없으면 빈 값이다
        self.default_para = ""
        self.default_table = ""
        if not data:
            return
        try:
            root = ET.fromstring(data)
        except ET.ParseError:
            return
        defaults = root.find(W + "docDefaults")
        if defaults is not None:
            found = defaults.find(".//" + W + "sz")
            if found is not None:
                self.default_size = _int(found.get(W + "val"))
            ppr = defaults.find(W + "pPrDefault/" + W + "pPr")
            self.defaults = Style(space_before=spacing(ppr)[0],
                                  **_format(ppr))

        for node in root.findall(W + "style"):
            ident = node.get(W + "styleId") or ""
            name = node.find(W + "name")
            based = node.find(W + "basedOn")
            if (node.find(W + "tblPr") is not None
                    or node.find(W + "tblStylePr") is not None):
                self.table_nodes.append(
                    (ident,
                     based.get(W + "val", "") if based is not None else "",
                     node))
            outline = node.find(W + "pPr/" + W + "outlineLvl")
            kind = node.get(W + "type") or "paragraph"
            if _toggle_attr(node.get(W + "default")):
                if kind == "paragraph" and not self.default_para:
                    self.default_para = ident
                if kind == "table" and not self.default_table:
                    self.default_table = ident
            self._raw[ident] = Style(
                ident=ident,
                name=(name.get(W + "val", "") if name is not None else ""),
                based=(based.get(W + "val", "") if based is not None else ""),
                outline=_int(outline.get(W + "val")
                             if outline is not None else None),
                keep_next=node.find(W + "pPr/" + W + "keepNext") is not None,
                page_break_before=_toggle(
                    node.find(W + "pPr/" + W + "pageBreakBefore")),
                size=_int(_sz(node)), bold=_bold(node),
                space_before=_int(_before(node)),
                num_id=_num(node)[0], num_ilvl=_num(node)[1],
                **_format(node.find(W + "pPr")))

    def known(self, ident: str) -> bool:
        """styles.xml 에 그 `styleId` 가 있는가."""
        return bool(ident) and ident in self._raw

    def resolve(self, ident: str) -> Style:
        """체인을 걷어 `name`·`outline`·`keepNext` 를 채운다.

        가장 가까운 선언이 이긴다. 끊기면 거기서 멈추고 `broken=True` 를 단다.
        """
        if not ident:
            return Style()
        if ident in self._cache:
            return self._cache[ident]
        node = self._raw.get(ident)
        if node is None:
            # 문단이 없는 스타일을 가리킨다. 실측상 다섯 문서 모두 0건이지만
            # 방어한다 — 조용히 빈 값을 주면 원인을 못 찾는다.
            out = Style(ident=ident, broken=True)
            self._cache[ident] = out
            return out
        name, outline, keep = node.name, node.outline, node.keep_next
        brk = node.page_break_before
        size, bold, before = node.size, node.bold, node.space_before
        num_id, num_ilvl = node.num_id, node.num_ilvl
        form = {key: getattr(node, key) for key in _FORMAT}
        broken = False
        cur, seen = node.based, {ident}
        for _ in range(_MAX_CHAIN):
            if not cur:
                break
            if cur in seen or cur not in self._raw:
                broken = bool(cur)
                break
            seen.add(cur)
            parent = self._raw[cur]
            name = name or parent.name
            if outline is None:
                outline = parent.outline
            keep = keep or parent.keep_next
            # **`None` 일 때만 물려받는다.** 자식이 `False`(끔)를 선언했으면
            # 부모의 켬이 되살아나면 안 된다
            if brk is None:
                brk = parent.page_break_before
            if size is None:
                size = parent.size
            if bold is None:
                bold = parent.bold
            if before is None:
                before = parent.space_before
            # **`numId` 와 `ilvl` 은 함께 움직인다.** `numId` 를 물려받을
            # 때 `ilvl` 만 자기 것을 쓰면 다른 목록의 수준을 가리킨다
            if num_id is None:
                num_id, num_ilvl = parent.num_id, parent.num_ilvl
            # **`line` 과 `lineRule` 도 함께 움직인다** (D-157) — 위와 같은 까닭
            if form["line"] is None:
                form["line"], form["line_rule"] = parent.line, parent.line_rule
            for key in _FORMAT:
                if key not in ("line", "line_rule") and form[key] is None:
                    form[key] = getattr(parent, key)
            cur = parent.based
        out = Style(ident=ident, name=name, own=node.name,
                    based=node.based, outline=outline,
                    keep_next=keep,
                    page_break_before=brk,
                    size=size, bold=bold, space_before=before,
                    num_id=num_id, num_ilvl=num_ilvl,
                    broken=broken, **form)
        self._cache[ident] = out
        return out
