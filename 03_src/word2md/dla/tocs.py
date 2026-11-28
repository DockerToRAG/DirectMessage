# -*- coding: utf-8 -*-
"""목차 라벨 — `toc_field` · `toc_style` · `toc_gallery` (F8-2).

**라벨만 낸다.** 제목을 해제하는 판정은 F8-3 이 `dla/headings.py` **한
곳에서** 한다 (D-01 · "제목 판정은 한 곳에서만").

## 세 신호를 왜 따로 담는가

TOC-1 측정(`05_external/results/TOC1_evidence.txt` §3)이 셋이 **갈리는**
것을 보였다 — 필드 결과 구역 안이면서 `toc N` 이 아닌 문단 194개,
`docPartGallery` 만 있는 문단 7개, 구역 밖 `toc N` 45개. 하나로 합치면
그 갈림이 사라진다.

    toc_field     문단이 속한 목차 필드의 **결과 구역**. `ident` 와
                  캡션 목록 여부를 적는다. 없으면 `-1`
    toc_style     적용된 스타일이 **자신의 `w:name`** 으로 `toc N` 이라고
                  말할 때의 N. 물려받은 이름은 쓰지 않는다 (`own_key`)
    toc_gallery   `w:docPartGallery` 가 `Table of Contents` 인 `w:sdt`
                  안인가. **기록만 한다** — 판정에 쓰지 않는다

`toc N` · `TOC` · `PAGEREF` · `Table of Contents` 는 **명세가 정한
식별자**다. 자연어 낱말 목록이 아니다.

## 근거

목차 필드의 결과는 Word 가 **본문 제목을 복사해** 만든 것이므로 그 안의
문단은 본문 제목이 아니다.
"""

from __future__ import annotations

import dataclasses
import re
from typing import Optional, Sequence, Tuple

from .. import ir0
from . import walk

# 명세가 정한 식별자
GALLERY = "Table of Contents"
TOC_STYLE = re.compile(r"^toc(\d+)$")
_SWITCH = re.compile(r"\\([a-zA-Z])")
# 캡션 목록(그림·표 목차)을 만드는 스위치. `\c` 는 `SEQ` 식별자로,
# `\a` 는 캡션 라벨 없이 만든다
_CAPTION = ("c", "a")


@dataclasses.dataclass(frozen=True)
class TocLabel:
    """문단 하나의 목차 신호. **셋을 합치지 않는다.**"""

    path: str = ""
    field: int = -1                 # 목차 필드의 `ident`. 없으면 -1
    caption: bool = False           # 그 필드가 캡션 목록인가
    style: Optional[int] = None     # `toc N` 의 N. 아니면 `None`
    gallery: bool = False           # `docPartGallery` sdt 안인가


def caption_list(code: str) -> bool:
    """`\\c`·`\\a` 가 붙은 목차는 **캡션 목록**이다 (그림·표 목차)."""
    return any(one in _CAPTION for one in _SWITCH.findall(code or ""))


def label(doc: ir0.Document,
          sites: Sequence[walk.Site]) -> Tuple[TocLabel, ...]:
    """세 신호 가운데 **하나라도** 있는 문단에만 라벨을 붙인다."""
    boxes = tuple(path for path, item in walk.sdts(doc)
                  if item.gallery == GALLERY)
    out = []
    for site in sites:
        marks = [one for one in site.para.fields
                 if one.kind == "TOC" and one.part == "result"]
        found = TOC_STYLE.match(site.para.style.own_key)
        inside = any(site.path.startswith(prefix) for prefix in boxes)
        if not marks and found is None and not inside:
            continue
        first = marks[0] if marks else None
        out.append(TocLabel(
            path=site.path,
            field=first.ident if first is not None else -1,
            caption=bool(first is not None and caption_list(first.code)),
            style=int(found.group(1)) if found is not None else None,
            gallery=inside))
    return tuple(out)
