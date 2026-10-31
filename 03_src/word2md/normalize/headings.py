"""패스 0 — 헤딩 수준 판정."""

from __future__ import annotations

import dataclasses
import re
from typing import Tuple

from .. import model
from .tree import map_blocks

# 마크다운 헤딩은 6단계뿐이다. 더 깊은 구조는 여기서 뭉개진다.
MAX_LEVEL = 6

# `Title` -> `#`, `Heading N` -> `#` N+1 개 (features.md 변환 규약).
TITLE_LEVEL = 1

# 워드 헤딩은 1~9 단계다. `Heading 0` 은 존재하지 않는다.
_HEADING_NAME = re.compile(r"^heading([1-9])$")

# OOXML 이 '본문 텍스트'로 정의한 개요 수준.
_OUTLINE_BODY = 9


def _normalized(name: str) -> str:
    """소문자화 + 공백 제거.

    `"Heading 1"`(이 픽스처), `"heading 1"`(실제 워드), `"Heading1"` 을 모두
    `heading1` 로 모은다.
    """
    return "".join(name.lower().split())


def _level_from_name(name: str) -> int:
    """스타일 이름에서 헤딩 수준을 읽는다. 헤딩이 아니면 0."""
    key = _normalized(name)
    if key == "title":
        return TITLE_LEVEL
    matched = _HEADING_NAME.match(key)
    if matched is None:
        return 0
    return min(int(matched.group(1)) + 1, MAX_LEVEL)


def _heading_level(para: model.Paragraph) -> int:
    """증거로부터 헤딩 수준을 판정한다. 본문이면 0.

    우선순위는 `outline_level` > `style_name` > `style` 이다. 앞쪽이 문서의
    구조적 선언이고 뒤쪽으로 갈수록 추측이다. `outlineLvl 0` 이 `Heading1`
    이고 그것이 `##` 이므로 수준은 +2 가 된다.
    """
    outline = para.outline_level
    if 0 <= outline < _OUTLINE_BODY:
        return min(outline + 2, MAX_LEVEL)
    if outline == _OUTLINE_BODY:
        return 0
    return _level_from_name(para.style_name) or _level_from_name(para.style)


def _classify(blocks: Tuple[model.Block, ...]) -> Tuple[model.Block, ...]:
    return map_blocks(
        blocks,
        lambda para: dataclasses.replace(para, level=_heading_level(para)))


def normalize_heading_levels(doc: model.Document) -> model.Document:
    """패스 11 — 문서의 최상위 헤딩을 `#` 로 끌어올린다 (RQ-NM-12).

    `Heading N` -> `N+1` 매핑은 `#` 자리를 `Title` 스타일에 비워 둔다. `Title` 이
    없는 문서에서는 `#` 이 통째로 비어 헤딩 전체가 한 단계 밀린다. 정답지 두
    건이 **모두** 최상위를 `#` 로 요구하므로, 기준은 절대 수준이 아니라 문서
    안에서의 상대 깊이다.

    **간격은 보존한다** — `2, 4` 는 `1, 3` 이 된다. 빈 수준을 메우면 저자가
    의도한 깊이 차이가 지워진다.

    기준은 **최상위** 블록만으로 잡는다. 셀 안의 문단은 한 줄로 합쳐져 `#` 을
    받지 못하므로 그것이 기준을 잡으면 본문 헤딩이 엉뚱하게 밀린다. 다만 당기는
    것은 셀 안쪽까지 같은 폭으로 한다 — 평탄화로 올라오면 본문 흐름에 섞이므로
    수준 체계가 어긋나면 안 된다. 기준보다 얕은 셀 헤딩은 1 에서 멈춘다.

    패스 3 뒤에 와야 한다. 평탄화가 셀 헤딩을 최상위로 올리므로, 먼저 돌면 그
    헤딩이 기준 계산에서 빠진다.
    """
    levels = [block.level for block in doc.blocks
              if isinstance(block, model.Paragraph) and block.level]
    offset = min(levels) - 1 if levels else 0
    if offset <= 0:
        return doc

    def lift(para: model.Paragraph) -> model.Paragraph:
        if not para.level:
            return para
        return dataclasses.replace(para, level=max(para.level - offset, 1))

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, lift))


def detect_headings(doc: model.Document) -> model.Document:
    """패스 0 — 헤딩 수준을 판정한다. 구조는 바꾸지 않는다.

    헤딩 매핑은 `features.md` 의 변환 규약에 올라있는 정책이므로 리더가 아니라
    패스에 있어야 한다. 리더는 증거만 기록한다.

    표 셀 안의 문단도 분류한다. 레이아웃 표 평탄화가 셀 내용을 본문 흐름으로
    올리므로, 여기서 빼면 올라온 문단이 본문으로 남는다.
    """
    return dataclasses.replace(doc, blocks=_classify(doc.blocks))
