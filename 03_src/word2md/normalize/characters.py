"""패스 9 — 문자와 공백 정규화."""

from __future__ import annotations

import dataclasses
import re
import unicodedata

from .. import model
from .tree import map_blocks

# 규약이 정규화 대상으로 정한 문자 (features.md 변환 규약).
# `×` `°` `μ` `—` `→` 와 천단위 쉼표는 **원문 유지**이므로 넣지 않는다.
_CHAR_MAP = {
    "−": "-",      # MINUS SIGN -> HYPHEN-MINUS (F33)
    "“": '"',      # 스마트 겹따옴표 (F32, 결정 D-02)
    "”": '"',
    "‘": "'",      # 스마트 홑따옴표. 픽스처에는 0건이라 golden 검증 없음
    "’": "'",
}


def _normalize_run_text(text: str) -> str:
    """한 런 안에서만 처리한다. 양끝 제거는 호출자가 문단 단위로 한다."""
    text = unicodedata.normalize("NFC", text)
    for source, target in _CHAR_MAP.items():
        text = text.replace(source, target)
    # 연속 공백을 1칸으로. 탭(`w:tab`)도 여기서 공백이 된다.
    return re.sub(r"\s+", " ", text)


def normalize_characters(doc: model.Document) -> model.Document:
    """패스 9 — 문자와 공백을 정규화한다 (F32, F33, 결정 D-08).

    **런마다 `strip()` 하면 안 된다.** `"본 문서는 "` + `"SAT-EDGE-100"` 처럼
    런 경계의 공백이 사라져 단어가 붙는다. 실측상 연속 공백 8건이 전부 런 내부에
    있고 경계에 걸친 것은 0건이므로 다음 세 단계로 나눈다.

      1. 각 런 안에서 연속 공백을 1칸으로 축약
      2. 문단의 첫 텍스트 런만 앞쪽을 떼어냄 (비면 다음 런으로 이어서)
      3. 문단의 마지막 텍스트 런만 뒤쪽을 떼어냄

    장식 이미지를 뗀 뒤 드러나는 선행 공백도 2단계가 처리한다. 다만 2단계는
    이미지를 건너뛰고 첫 **텍스트** 런을 다듬으므로, 패스 7 과의 순서에는
    의존하지 않는다 (순서를 뒤집어 확인했다).
    """
    def fix(para: model.Paragraph) -> model.Paragraph:
        inlines = list(para.inlines)
        run_positions = [index for index, item in enumerate(inlines)
                         if isinstance(item, model.Run)]
        for index in run_positions:
            inlines[index] = dataclasses.replace(
                inlines[index], text=_normalize_run_text(inlines[index].text))
        for index in run_positions:
            trimmed = inlines[index].text.lstrip()
            inlines[index] = dataclasses.replace(inlines[index], text=trimmed)
            if trimmed:
                break
        for index in reversed(run_positions):
            trimmed = inlines[index].text.rstrip()
            inlines[index] = dataclasses.replace(inlines[index], text=trimmed)
            if trimmed:
                break
        return dataclasses.replace(para, inlines=tuple(inlines))

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, fix))
