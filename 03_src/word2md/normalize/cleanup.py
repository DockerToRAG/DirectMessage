"""패스 1·2 — 내용 없는 흔적 제거.

둘을 한 모듈에 두는 이유는 패스 1 이 비운 문단을 패스 2 가 치우기 때문이다.
"""

from __future__ import annotations

import dataclasses
import re

from .. import model
from .tree import map_blocks


def remove_page_breaks(doc: model.Document) -> model.Document:
    """패스 1 — 페이지 나눔 런을 제거한다 (F30).

    런만 지운다. 비게 된 문단 제거는 패스 2 소관이다. 텍스트와 나눔이 한 런에
    같이 있으면 플래그만 끈다 — 텍스트까지 버리면 손실이다.

    출력만 보면 작성기가 빈 블록을 건너뛰므로 이 패스 없이도 흔적이 남지 않는다.
    그래도 두는 이유는 **뒤 패스의 인접성 전제**다. 표와 캡션 사이에 나눔 문단이
    끼면 패스 4 가 둘을 이웃으로 보지 못한다.
    """
    def strip_breaks(para: model.Paragraph) -> model.Paragraph:
        inlines = []
        for item in para.inlines:
            if not isinstance(item, model.Run) or not item.break_page:
                inlines.append(item)
            elif item.text:
                inlines.append(dataclasses.replace(item, break_page=False))
        return dataclasses.replace(para, inlines=tuple(inlines))

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, strip_breaks))


# 빈 문단 판정에 쓰는 공백 집합. 파이썬의 `str.isspace()` 는 제로폭 문자를
# 공백으로 보지 않으므로 직접 나열한다.
_BLANKISH = re.compile(r"^[\s​‌‍﻿]*$")


def _is_blank_text(text: str) -> bool:
    return bool(_BLANKISH.match(text))


def _has_content(item: model.Inline) -> bool:
    """텍스트가 아닌 내용을 담았는지. 담았으면 빈 문단이 아니다.

    이미지가 하나다 — 단독 이미지 문단이 6개이고, 장식 아이콘 문단의 제거는
    패스 7 소관이다.

    아직 번역되지 않은 수식이 둘이다. 수식 런은 `text` 가 비어 있어서 이 예외가
    없으면 **블록 수식이 문단째 사라진다** — 패스 2 는 번역(패스 13)보다 먼저
    한 번 돌기 때문이다.
    """
    if isinstance(item, model.Image):
        return True
    return isinstance(item, model.Run) and bool(item.omml)


def remove_blank_paragraphs(doc: model.Document) -> model.Document:
    """패스 2 — 내용 없는 문단을 제거한다 (F31).

    판정은 런 존재 여부가 아니라 **내용** 기준이다. 스페이서 문단은
    `<w:t></w:t>` 를 가진 런을 품고 있어서 "런이 없으면 빈 문단"으로 보면 놓친다.

    **이미지나 번역 전 수식이 있으면 텍스트가 없어도 남긴다** (`_has_content`).

    패스 1 과 같은 이유로 둔다 — 작성기가 빈 블록을 건너뛰므로 출력 효과는
    겹치지만, 표 사이에 끼인 스페이서를 치워야 패스 4 가 연속 표 묶음을 본다.

    **`PASSES` 에 두 번 들어간다.** 패스 7 이 장식 아이콘을 떼고 패스 9 가 공백을
    떼면 그때 비는 문단이 생기는데 앞쪽 실행은 이미 지나갔다. 뒤쪽에서 한 번 더
    돌지 않으면 내용 없는 문단이 IR 에 남는다.
    """
    def drop_if_blank(para: model.Paragraph):
        if any(_has_content(item) for item in para.inlines):
            return para
        return None if _is_blank_text(para.text) else para

    return dataclasses.replace(
        doc, blocks=map_blocks(doc.blocks, drop_if_blank))
