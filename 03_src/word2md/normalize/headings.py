"""패스 0·11·18 — 헤딩 수준 판정."""

from __future__ import annotations

import collections
import dataclasses
import re
from typing import List, Tuple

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

# 본문에 적힌 절 번호. `1.` / `2.1` / `3.1.1` 꼴만 본다. 뒤따르는 첫 글자를 함께
# 잡아 두는 것은 `2026. 01 ~ 2026. 09` 를 걸러내기 위해서다.
_SECTION_NUMBER = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(\S)")

# 번호 깊이가 형제와 이어졌다고 보는 최소 개수. 외톨이 번호는 헤딩이 아니다.
_MIN_SIBLINGS = 2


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


def _section_depth(para: model.Paragraph) -> int:
    """본문에 적힌 절 번호의 깊이. 절 번호가 아니면 0.

    목록 문단은 보지 않는다 — 워드는 번호 목록의 번호를 `w:numPr` 로 생성하므로
    `w:t` 에 번호가 없다(실측: 5개 문서의 목록 문단 전부). 본문에 번호가 적힌
    목록 문단은 손으로 적은 것이고, 목록 선언이 있으면 목록이다.
    """
    if para.list_id:
        return 0
    matched = _SECTION_NUMBER.match(para.text.strip())
    if matched is None or matched.group(2).isdigit():
        return 0
    return matched.group(1).count(".") + 1


def detect_heading_numbering(doc: model.Document) -> model.Document:
    """패스 18 — 본문에 적힌 절 번호로 헤딩 수준을 매긴다 (RQ-NM-19).

    스타일을 전혀 쓰지 않는 문서를 위한 **폴백**이다. 판정은 문단마다가 아니라
    **문서 단위 1회**다 — 번호 후보를 전부 모은 뒤 그 집합에 `level` 이 하나라도
    있으면 전부 포기한다. 섞으면 같은 문서 안에서 두 체계의 오프셋이 엇갈려
    계층이 뒤틀린다. 5개 문서 실측에서 번호 깊이와 스타일 수준의 차이는 문서마다
    상수였고(1 또는 2) 그 상수는 패스 11 이 걷어내므로, 스타일이 있는 문서에
    번호를 덧칠할 이유가 없다.

    관문이 보는 것은 문서 전체가 아니라 **번호 후보군**이다. 문서 전체에서
    `level` 을 세면 잘못 붙은 스타일 한 건이 폴백을 죽인다 — `sample.docx` 가
    그 모양으로, 그림 캡션 하나에 `heading 3` 이 붙어 있고 절 제목에는 스타일이
    전혀 없다. 전체를 세는 관문은 5개 문서 전부에서 아무 일도 하지 않았다.

    수준은 **번호 깊이 + 1** 이다. 정답지에 맞춘 값이 아니라 기존 동작과의
    일관성이다 — 스타일이 있는 문서에서 `Title` 이 `#` 을 차지하고 `Heading 1`
    이 `##` 로 떨어진다(`L1_naive_spec` 실측: `1. 개요` 가 2). `#` 자리는 문서
    제목 몫이고 번호 절은 절이므로 `##` 부터 시작한다.

    쓰는 패턴은 `N.` / `N.M` / `N.M.K` 하나뿐이다. 5개 문서 전수 조사에서 그
    꼴이 31건, `제N장`·`N)`·`가.`·`A.`·`Ⅰ.` 은 0건이었다. 없는 패턴을 넣는
    만큼 다음 문서에서 틀린다.

    오탐은 두 가지로 막는다. ① 번호 뒤 내용이 숫자로 시작하면 절 제목이 아니다
    (`2026. 01 ~ 2026. 09`). ② 같은 깊이의 번호가 둘 이상이어야 그 깊이를
    채택한다 — 손으로 적은 절차의 한 줄이 절 제목으로 승격되면 계층이 거짓이
    된다. 깊이마다 따로 세는 가장 단순한 검사이므로, `1.` 하나에 `1.1`·`1.2` 가
    달린 문서에서는 하위만 올라간다.

    **패스 11 뒤에 와야 한다.** 번호는 절대 깊이를 이미 담고 있어 재기준화
    대상이 아니다 — `3.1.1` 은 문서 안 다른 헤딩과 무관하게 3단이다. 앞에 두면
    패스 11 이 가장 얕은 번호 헤딩을 `#` 로 끌어올려 제목 자리를 뺏는다.

    최상위 블록만 본다. 셀 안의 문단은 한 줄로 합쳐져 `#` 을 받지 못하므로,
    올려 두면 갈 곳이 없다.

    멱등성은 관문에서 나온다 — 두 번째 적용에서는 후보군에 `level` 이 있다.
    """
    found: List[Tuple[int, int]] = []
    for index, block in enumerate(doc.blocks):
        if not isinstance(block, model.Paragraph):
            continue
        depth = _section_depth(block)
        if depth:
            found.append((index, depth))
    if not found or any(doc.blocks[index].level for index, _ in found):
        return doc

    siblings = collections.Counter(depth for _, depth in found)
    levels = {index: min(depth + 1, MAX_LEVEL) for index, depth in found
              if siblings[depth] >= _MIN_SIBLINGS}
    if not levels:
        return doc
    blocks = tuple(
        dataclasses.replace(block, level=levels[index])
        if index in levels else block
        for index, block in enumerate(doc.blocks))
    return dataclasses.replace(doc, blocks=blocks)
