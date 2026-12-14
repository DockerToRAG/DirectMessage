# -*- coding: utf-8 -*-
"""`_rels/*.rels` 조회.

**조회만 한다. 판단하지 않는다.** `rId9` 가 `word/media/fig1.png` 를 가리킨다는
사실을 돌려줄 뿐, 그 그림을 어디에 쓸지는 뒤 단계가 정한다.

## 왜 필요한가

`document.xml` 은 그림과 링크를 **참조로만** 적는다.

    <a:blip r:embed="rImgA"/>            그림
    <w:hyperlink r:id="rLink">…          링크

참조를 풀지 않으면 둘 다 미해결로 남는다 — 그리고 링크 쪽이 더 심각하다.
링크의 **글자와 URL 이 다르다.** `L1_spec02` 의 링크 글자는 `사내 표준 포털`
이고 URL 은 `https://standards.example.co.kr/GR-HS-0311` 이다. 정답지는
`[사내 표준 포털](https://standards.example.co.kr/GR-HS-0311)` 을 요구하는데,
`rels` 없이는 **글자 어디에도 URL 이 없으므로 복원 경로가 없다.**

## 내부와 외부를 가른다

`TargetMode="External"` 이면 URL 이고, 없으면 패키지 안의 경로다.

내부 경로는 `Target` 이 파트 기준 상대 경로(`media/fig1.png`)이므로 **패키지
기준으로 정규화**한다 (`word/media/fig1.png`). 정규화하지 않으면 파트마다
기준이 달라 같은 문자열이 다른 파일을 가리킨다.

**단 `/` 로 시작하는 `Target` 은 이미 패키지 뿌리 기준이다** (OPC). 그것을
파트 기준으로 다루면 `word/word/footer1.xml` 이 되어 파트를 잃는다 (F-40).
두 꼴의 판별은 `raw.startswith("/")` 하나이고 증인은 `04_check/rels.py` 에
있다.

## 파트마다 따로 있다

    word/_rels/document.xml.rels
    word/_rels/header1.xml.rels      ← L1_naive_spec 에 실제로 있다
    word/_rels/footnotes.xml.rels

그래서 파트 이름으로 묶어 담는다. 같은 코드를 파트마다 적용하는 것이라
파트 하나만을 위한 분기가 아니다.

## 본문 파트도 관계로 찾는다

본문 파트는 패키지 뿌리 관계(`_rels/.rels`)의 `officeDocument` 관계가
가리키는 파트다 (OPC · F-11). `word/document.xml` 은 관례의 이름일 뿐이고
묶음이 `word/document2.xml` 처럼 달리 쓸 수 있다. 뿌리 관계는 파트 `""` 로
담기고(`_owner`), 본문의 관계 파일은 본문 파트 이름을 따른다
(`word/_rels/document2.xml.rels`). 그래서 `target` 이 파트를 받지 않으면
**본문 파트**(`main`)의 관계에서 찾는다.

관계의 종류는 다른 관계와 같이 `Type` 의 마지막 조각으로 본다 — transitional
(`http://schemas.openxmlformats.org/officeDocument/2006/relationships/…`)과
strict(`http://purl.oclc.org/ooxml/officeDocument/relationships/…`)의
`officeDocument` 가 같은 조각으로 끝난다. 관계가 없거나 그 파트가 묶음에
없으면 관례의 이름으로 되돌아간다. 증인은 `04_check/rels.py` ⑤ 에 있다.
"""

from __future__ import annotations

import dataclasses
import posixpath
import xml.etree.ElementTree as ET
from typing import Collection, Dict, Mapping, Optional

R = "{http://schemas.openxmlformats.org/package/2006/relationships}"

# 관례의 본문 이름. 뿌리 관계가 본문을 가리키지 않거나 그 파트가 묶음에
# 없을 때만 쓴다 (F-11)
MAIN = "word/document.xml"


@dataclasses.dataclass(frozen=True)
class Target:
    """참조 하나의 대상. `known` 이 거짓이면 풀지 못한 것이다."""

    path: str = ""          # 내부 — 패키지 기준 경로. 예: word/media/fig1.png
    url: str = ""           # 외부 — Target 원문
    kind: str = ""          # Type 의 마지막 조각. image | hyperlink | …
    external: bool = False

    @property
    def known(self) -> bool:
        return bool(self.path or self.url)


class Rels:
    """패키지의 `.rels` 를 파트별로 담고 `rId` 로 조회한다."""

    def __init__(self, data: Optional[Mapping[str, bytes]] = None,
                 names: Collection[str] = ()) -> None:
        # 파트 경로("word/document.xml") → rId → Target. 뿌리의
        # `_rels/.rels` 는 파트 "" 다
        self._by_part: Dict[str, Dict[str, Target]] = {}
        for name, blob in sorted((data or {}).items()):
            part = _owner(name)
            self._by_part[part] = _parse(blob, posixpath.dirname(part))
        # 본문 파트 — 뿌리 관계의 `officeDocument` 대상 가운데 `names`(묶음의
        # 파트 이름)에 있는 첫 것. 없으면 관례의 이름이다 (머리말 참조)
        self.main = next((one.path for _, one in
                          self.by_kind("", ("officeDocument",))
                          if one.path in names), MAIN)

    def target(self, rid: str, part: Optional[str] = None) -> Target:
        """`part` 의 관계에서 `rid` 를 찾는다. 주지 않으면 본문 파트다."""
        if not rid:
            return Target()
        return self._by_part.get(self.main if part is None else part,
                                 {}).get(rid, Target())

    def by_kind(self, part: str, kinds) -> Tuple[Tuple[str, Target], ...]:
        """한 파트의 관계 중 `kinds` 에 드는 것을 `rId` 순으로 낸다.

        **파일 이름으로 파트를 찾지 않기 위한 것이다.** 관계의 `Type` 이
        유일하게 믿을 수 있는 선언이고, 이름은 관례일 뿐이다.
        """
        want = set(kinds)
        got = self._by_part.get(part, {})
        return tuple((rid, got[rid]) for rid in sorted(got)
                     if got[rid].kind in want and not got[rid].external)


def _owner(rels_name: str) -> str:
    """`word/_rels/header1.xml.rels` → `word/header1.xml`."""
    base = posixpath.dirname(posixpath.dirname(rels_name))
    leaf = posixpath.basename(rels_name)
    if leaf.endswith(".rels"):
        leaf = leaf[:-len(".rels")]
    return posixpath.join(base, leaf) if base else leaf


def _parse(blob: bytes, base: str) -> Dict[str, Target]:
    out: Dict[str, Target] = {}
    try:
        root = ET.fromstring(blob)
    except ET.ParseError:
        return out
    for node in root.findall(R + "Relationship"):
        rid = node.get("Id") or ""
        raw = node.get("Target") or ""
        kind = (node.get("Type") or "").rsplit("/", 1)[-1]
        if (node.get("TargetMode") or "Internal") == "External":
            out[rid] = Target(url=raw, kind=kind, external=True)
        else:
            # 파트 기준 상대 경로를 패키지 기준으로 올린다.
            #
            # **`/` 로 시작하는 `Target` 은 이미 패키지 뿌리 기준이다** (OPC).
            # `base` 와 이으면 `word/word/footer1.xml` 이 되고 그 파일이
            # 없으므로 `parse` 가 그 파트를 통째로 건너뛴다 (F-40).
            where = raw if raw.startswith("/") else posixpath.join(base, raw)
            path = posixpath.normpath(where).lstrip("/")
            out[rid] = Target(path=path, kind=kind)
    return out
