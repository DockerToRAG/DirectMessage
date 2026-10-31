"""패스 7 — 장식용 소형 이미지 제거."""

from __future__ import annotations

import dataclasses

from .. import model
from .tree import map_blocks

# 장식 이미지 판정 임계값(픽셀). 가로·세로가 모두 이 값 미만이면 장식으로 본다.
DECORATIVE_PX = 40


def remove_decorative_images(doc: model.Document) -> model.Document:
    """패스 7 — 장식용 소형 이미지를 제거한다 (F23).

    가로·세로가 **모두** 임계값 미만일 때만 지운다. 한 변만 작은 것은 구분선
    같은 것일 수 있어 장식으로 단정하면 안 된다.

    문단 텍스트는 남긴다. 아이콘을 떼면 선행 공백이 드러나는데 그 정리는 패스 9
    소관이다.
    """
    def strip_icons(para: model.Paragraph) -> model.Paragraph:
        inlines = tuple(
            item for item in para.inlines
            if not (isinstance(item, model.Image)
                    and item.width.px < DECORATIVE_PX
                    and item.height.px < DECORATIVE_PX))
        return dataclasses.replace(para, inlines=inlines)

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, strip_icons))
