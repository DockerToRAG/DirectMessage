# -*- coding: utf-8 -*-
"""`w:startOverride` 선언을 **원문에서** 읽는다 (D-101 · Q-67).

`04_check/startover.py` 의 **측정 쪽**이다. 제품을 import 하지 않고
`zipfile` + `xml.etree` 로만 `word/numbering.xml` 을 읽는다 —
**베끼면 자명하게 초록이 된다** (`fullrow.py` 와 같은 꼴).

읽는 것은 **선언 하나**다.

    w:num[@w:numId] / w:lvlOverride[@w:ilvl] / w:startOverride/@w:val

**실효값 합성(`w:start` 와의 병합)은 하지 않는다.** 그것은 제품의 규칙이고,
여기서 다시 쓰면 두 구현이 같은 규칙을 베껴 독립이 사라진다. 이 파일이 아는
것은 "그 자리에 그 값이 **선언됐다**" 뿐이다.
"""

from __future__ import annotations

import xml.etree.ElementTree as ET
import zipfile
from typing import Dict, Optional, Tuple

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# (numId, ilvl) → w:startOverride/@w:val. 값을 읽을 수 없으면 `None`
Decls = Dict[Tuple[str, int], Optional[int]]


def _int(text) -> Optional[int]:
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def of_numbering(data: bytes) -> Decls:
    """`numbering.xml` 바이트 하나에서 선언을 꺼낸다."""
    out: Decls = {}
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        return out
    for node in root.findall(W + "num"):
        num_id = node.get(W + "numId", "")
        for item in node.findall(W + "lvlOverride"):
            ilvl = _int(item.get(W + "ilvl", ""))
            if ilvl is None:
                continue
            mark = item.find(W + "startOverride")
            if mark is None:
                continue
            out[(num_id, ilvl)] = _int(mark.get(W + "val"))
    return out


def declared(path: str) -> Decls:
    """`.docx` 하나의 선언 전부. `numbering.xml` 이 없으면 빈 것."""
    try:
        handle = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile):
        return {}
    with handle:
        try:
            data = handle.read("word/numbering.xml")
        except KeyError:
            return {}
    return of_numbering(data)
