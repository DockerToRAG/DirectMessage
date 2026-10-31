"""목록 번호 해석.

`numbering.xml` 은 두 단계다 — `w:num` 이 `numId` 를 `abstractNumId` 로
매핑하고, `w:abstractNum` 이 실제 번호 형식을 담는다. 이 매핑은 항등이 아니다.
이 픽스처에서 numId 3 은 abstract 5 를, numId 4 는 abstract 3 을, numId 5 는
abstract 4 를 가리킨다. 한 단계로 착각하면 글머리 기호와 번호가 뒤바뀐다.

`lvlText`(`•` `–` `%1.` `[%1]`)는 내보내지 않는다. 원문 본문에는 번호 문자가
들어 있지 않고 마크다운 기호는 새로 생성하는 것이다. 기존 엔진 3종은 이 값을
본문에 주입해 F07~F10 을 틀렸다 (RQ-NUM-04).
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET
from typing import Dict, Optional

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# 마크다운에는 순서 있는 목록과 없는 목록뿐이다. 나머지 numFmt
# (`lowerLetter`, `lowerRoman` 등)는 번호 목록으로 간다.
UNORDERED_FORMATS = frozenset({"bullet", "none"})


@dataclasses.dataclass(frozen=True)
class ListFormat:
    """목록 항목의 종류. 번호 문자는 담지 않는다."""

    ordered: bool = False
    level: int = 0


def _int(value) -> Optional[int]:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


class Numbering:
    """`numbering.xml` 해석기. 파트가 없는 묶음도 받는다."""

    def __init__(self, data: Optional[bytes]):
        self._abstract_of: Dict[int, int] = {}
        self._ordered: Dict[int, Dict[int, bool]] = {}
        if data is None:
            return
        root = ET.fromstring(data)
        for abstract in root.findall(W + "abstractNum"):
            abstract_id = _int(abstract.get(W + "abstractNumId"))
            if abstract_id is None:
                continue
            levels: Dict[int, bool] = {}
            for lvl in abstract.findall(W + "lvl"):
                ilvl = _int(lvl.get(W + "ilvl")) or 0
                num_fmt = lvl.find(W + "numFmt")
                value = "" if num_fmt is None else (num_fmt.get(W + "val") or "")
                levels[ilvl] = value not in UNORDERED_FORMATS
            self._ordered[abstract_id] = levels
        for num in root.findall(W + "num"):
            num_id = _int(num.get(W + "numId"))
            ref = num.find(W + "abstractNumId")
            if num_id is None or ref is None:
                continue
            abstract_id = _int(ref.get(W + "val"))
            if abstract_id is not None:
                self._abstract_of[num_id] = abstract_id

    def list_format(self, num_id, ilvl: int = 0) -> Optional[ListFormat]:
        """`numId` 가 가리키는 목록 종류. 정의에 없으면 None.

        목록이 없는 문서에는 `numbering.xml` 자체가 없고, 본문이 정의되지 않은
        `numId` 를 가리킬 수도 있다. 둘 다 정상 입력이므로 예외가 아니다.
        """
        abstract_id = self._abstract_of.get(_int(num_id))
        if abstract_id is None:
            return None
        levels = self._ordered.get(abstract_id)
        if not levels:
            return None
        ordered = levels.get(ilvl, levels[min(levels)])
        return ListFormat(ordered=ordered, level=ilvl)
