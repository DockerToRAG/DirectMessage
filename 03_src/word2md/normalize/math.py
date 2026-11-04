"""패스 13 — 수식 증거를 LaTeX 로 번역한다 (RQ-NM-14).

리더가 담아 둔 OOXML 수식 원문을 `omml.py` 로 번역해 런 텍스트에 넣고, **증거를
비운다.** `Cell.colspan`·`Cell.merged` 와 같은 수명이다 — 남겨 두면 같은 사실이
IR 에 두 번 있게 되고, 다시 적용할 때 울타리가 또 붙어 멱등성이 깨진다.

**문자 정규화(패스 9) 뒤에 둔다.** 패스 9 는 런 텍스트의 연속 공백을 1칸으로
줄이고 문단 양끝을 깎는데, LaTeX 의 공백은 의미가 있으므로 그 손을 타면 안 된다.
번역 전 수식 런은 `text` 가 비어 있어 패스 9 가 건드릴 것이 없다.

작성기는 고치지 않는다 — 번역 결과가 평범한 `Run.text` 이므로 이미 출력된다.
"""

from __future__ import annotations

import dataclasses
import xml.etree.ElementTree as ET

from .. import model, omml
from .tree import map_blocks

INLINE_FENCE = "$"
DISPLAY_FENCE = "$$"


def _fenced(xml: str) -> str:
    """수식 원문 하나를 울타리 친 LaTeX 로 바꾼다. 못 읽으면 빈 문자열.

    깨진 XML 로 변환 전체를 멈추지 않는다 — 수식 하나가 비는 것이 문서 하나를
    못 읽는 것보다 낫다. 비어 버린 문단은 뒤의 빈 문단 제거가 치운다.
    """
    try:
        node = ET.fromstring(xml)
    except ET.ParseError:
        return ""
    latex = omml.to_latex(node)
    if not latex:
        return ""
    fence = DISPLAY_FENCE if omml.is_display(node) else INLINE_FENCE
    return fence + latex + fence


def translate_math(doc: model.Document) -> model.Document:
    """수식 증거를 소비해 런 텍스트로 바꾼다."""
    def render(para: model.Paragraph) -> model.Paragraph:
        inlines = []
        for item in para.inlines:
            if isinstance(item, model.Run) and item.omml:
                item = dataclasses.replace(item, text=_fenced(item.omml),
                                           omml="")
            inlines.append(item)
        return dataclasses.replace(para, inlines=tuple(inlines))

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, render))
