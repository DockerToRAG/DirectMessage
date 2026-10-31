"""스타일 해석.

`styles.xml` 조회만 한다. 판정은 하지 않는다 — 헤딩 수준 결정은
`normalize.detect_headings` 패스 소관이다 (AGENTS.md 4).

답하는 것은 세 가지다.

  - 스타일의 이름(`w:name`)은 무엇인가
  - 스타일의 개요 수준(`w:outlineLvl`)은 무엇인가
  - 런의 굵게·기울임·등폭이 결국 켜져 있는가

이 픽스처의 `styles.xml` 에는 `Normal` 이 정의되지 않았는데 모든 문단 스타일이
그것을 `basedOn` 으로 가리킨다. `Hyperlink` 가 가리키는 `DefaultParagraphFont`
도 없다. 끊어진 참조에서 예외를 던지거나 체인을 포기하면 헤딩 전체를 잃는다 —
기존 엔진 3종이 구조 점수 0점을 받은 경로다.

색상과 글꼴 크기는 해석하지 않는다. 규약상 버리는 값이다 (RQ-STY-05).
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import Dict, Iterator, List, Optional

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# 등폭 글꼴 런은 인라인 코드가 된다 (F06). 규약이 명시한 것만 넣는다.
MONO_FONTS = frozenset({"consolas", "courier", "courier new"})

# `<w:b w:val="...">` 에서 끔으로 읽는 값들.
_OFF = frozenset({"0", "false", "off"})


@dataclasses.dataclass(frozen=True)
class RunFormat:
    """런에 최종 적용된 서식. 색상·글꼴 크기는 담지 않는다."""

    bold: bool = False
    italic: bool = False
    mono: bool = False


def _int(value) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _toggle(rpr: Optional[ET.Element], tag: str) -> Optional[bool]:
    """`<w:b/>` 는 켬, `<w:b w:val="0"/>` 은 끔, 없으면 지정 없음(None)."""
    node = None if rpr is None else rpr.find(W + tag)
    if node is None:
        return None
    value = node.get(W + "val")
    return True if value is None else value not in _OFF


def _mono(rpr: Optional[ET.Element]) -> Optional[bool]:
    """등폭 여부. 글꼴을 지정했는데 등폭이 아니면 상속된 등폭을 끈다."""
    node = None if rpr is None else rpr.find(W + "rFonts")
    if node is None:
        return None
    return (node.get(W + "ascii") or "").strip().lower() in MONO_FONTS


def _props(rpr: Optional[ET.Element]) -> Dict[str, Optional[bool]]:
    return {"bold": _toggle(rpr, "b"), "italic": _toggle(rpr, "i"),
            "mono": _mono(rpr)}


def _merge(base: Dict[str, Optional[bool]],
           props: Dict[str, Optional[bool]]) -> None:
    """지정된 값만 덮어쓴다. None 은 '건드리지 않음'이다."""
    for key, value in props.items():
        if value is not None:
            base[key] = value


class Styles:
    """`styles.xml` 해석기. 파트가 없는 묶음도 받는다."""

    def __init__(self, data: Optional[bytes]):
        self._rpr: Dict[str, ET.Element] = {}
        self._ppr: Dict[str, ET.Element] = {}
        self._names: Dict[str, str] = {}
        self._based_on: Dict[str, str] = {}
        self._tbl_borders: Dict[str, ET.Element] = {}
        self._known: set = set()
        self._defaults: Dict[str, Optional[bool]] = _props(None)
        if data is None:
            return
        root = ET.fromstring(data)
        doc_defaults = root.find(W + "docDefaults")
        if doc_defaults is not None:
            self._defaults = _props(doc_defaults.find(".//" + W + "rPr"))
        for style in root.findall(W + "style"):
            style_id = style.get(W + "styleId")
            if not style_id:
                continue
            self._known.add(style_id)
            name = style.find(W + "name")
            if name is not None and name.get(W + "val"):
                self._names[style_id] = name.get(W + "val")
            rpr = style.find(W + "rPr")
            if rpr is not None:
                self._rpr[style_id] = rpr
            borders = style.find(W + "tblPr/" + W + "tblBorders")
            if borders is not None:
                self._tbl_borders[style_id] = borders
            ppr = style.find(W + "pPr")
            if ppr is not None:
                self._ppr[style_id] = ppr
            parent = style.find(W + "basedOn")
            if parent is not None and parent.get(W + "val"):
                self._based_on[style_id] = parent.get(W + "val")

    def table_borders(self, style_id: str) -> Optional[ET.Element]:
        """표 스타일의 `tblBorders`. 체인에서 가장 가까운 선언을 돌려준다.

        `AGENTS.md` §4 가 배치용 표 판별 근거로 테이블 스타일 상속을 든다. 표
        자체에 테두리 속성이 없고 스타일만 지우는 문서가 실제로 있다.

        조회만 한다 — "그래서 배치용인가"는 판단이므로 여기서 하지 않는다.
        """
        found = None
        for ancestor in self._ancestry(style_id):
            borders = self._tbl_borders.get(ancestor)
            if borders is not None:
                found = borders
        return found

    def style_name(self, style_id: str) -> str:
        """스타일의 `w:name`. 정의에 없으면 빈 문자열.

        워드는 UI 언어와 무관하게 영어 정식 이름(`"heading 1"`)을 적으므로
        `styleId` 보다 안정적이다. 이 픽스처는 `"Heading 1"` 을 적는다.
        """
        return self._names.get(style_id or "", "")

    def outline_level(self, style_id: str) -> int:
        """스타일의 `w:outlineLvl`. 지정이 없으면 -1.

        0~8 은 헤딩 1~9 수준이고 9 는 OOXML 이 정의한 '본문 텍스트'다. 0 이
        유효한 값이므로 '없음'을 -1 로 구별한다.

        `basedOn` 체인을 따라가며 자식이 조상을 덮는다. 사용자 정의 스타일이
        `Heading1` 을 상속하는 흔한 모양을 잡기 위한 것이다.
        """
        level = -1
        for ancestor in self._ancestry(style_id):
            ppr = self._ppr.get(ancestor)
            node = None if ppr is None else ppr.find(W + "outlineLvl")
            if node is not None:
                value = _int(node.get(W + "val"))
                if value is not None:
                    level = value
        return level

    def run_format(self, *, para_style: str = "", char_style: str = "",
                   direct: Optional[ET.Element] = None) -> RunFormat:
        """런에 최종 적용되는 서식.

        우선순위는 뒤로 갈수록 높다 — `docDefaults`, 문단 스타일(상속 체인),
        문자 스타일, 직접 서식. 끄는 지정도 같은 우선순위를 따르므로 스타일이
        켠 굵게를 `<w:b w:val="0"/>` 로 뒤집을 수 있다 (RQ-STY-04).
        """
        merged = dict(self._defaults)
        for style_id in (para_style, char_style):
            for props in self._chain(style_id):
                _merge(merged, props)
        if direct is not None:
            _merge(merged, _props(direct))
        return RunFormat(bold=bool(merged["bold"]),
                         italic=bool(merged["italic"]),
                         mono=bool(merged["mono"]))

    def _ancestry(self, style_id: str) -> List[str]:
        """스타일과 조상들을 **조상부터** 순서대로 돌려준다.

        `basedOn` 이 정의되지 않은 이름을 가리키면 거기서 멈춘다. 순환 참조는
        방문 기록으로 끊는다 — 조작된 문서에서 멈춤 장애가 되기 때문이다.
        """
        order, seen = [], set()
        current = style_id
        while current and current in self._known and current not in seen:
            seen.add(current)
            order.append(current)
            current = self._based_on.get(current, "")
        order.reverse()
        return order

    def _chain(self, style_id: str) -> Iterator[Dict[str, Optional[bool]]]:
        """스타일과 조상들의 런 서식을 조상부터 순서대로 돌려준다."""
        for ancestor in self._ancestry(style_id):
            rpr = self._rpr.get(ancestor)
            if rpr is not None:
                yield _props(rpr)
