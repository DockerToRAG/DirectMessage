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


def lift_floating_images(doc: model.Document) -> model.Document:
    """패스 16 — 떠 있는 이미지를 매달린 문단 **바로 뒤**로 들어낸다 (RQ-NM-17).

    `wp:anchor` 는 XML 에서 **매달린 자리**에 적힌다. 그 자리가 문단의 첫 런이면
    직렬화가 `[img(...)]본문...` 으로 붙여 버리는데, Word 는 그 그림을 문단
    **옆**에 띄운다 (실측 `L2_complex_spec`: `positionH align=right`,
    `wrapSquare bothSides`).

    선형 마크다운에 "옆에 떠 있음"을 적을 방법이 없으니 앞·뒤를 골라야 한다.
    **뒤**를 고른다 — 세 가지 이유다.

    1. 더 나은 앵커가 없다. 픽스처 5종에 `w:bookmarkStart`·`instrText`(`REF`·
       `SEQ`)·`w:fldSimple` 이 **전부 0개**이고 본문이 `그림 N` 을 지목하는 문장도
       없다. OOXML 이 주는 위치 정보는 `positionV relativeFrom="paragraph"` —
       그 문단에 매달렸다는 사실뿐이다
    2. 앞에 두면 본문을 읽기 전에 그림이 끼어들고 캡션이 문단 하나만큼 멀어진다
    3. 뒤에 두면 `본문 → 그림 → 캡션` 순서가 되어 **패스 6 이 캡션을 인식한다**.
       패스 6 은 "이미지만 있는 문단" 다음을 캡션으로 보므로 이 패스가 앞에 와야
       한다

    인라인 이미지는 건드리지 않는다 — 글 흐름의 일부다. 증거(`floating`)도
    지우지 않는다: 묶음 D 가 배치 정보를 쓴다.

    **이미지 등장 순서를 바꿀 수 있다.** 한 문단에 인라인과 떠 있는 것이 섞여
    있고 떠 있는 쪽이 앞이면, 들어내면서 뒤로 간다. `media` 모듈의 번호는 정규화
    **뒤**의 등장 순서를 쓰므로(패스 3 과 같은 성질) 배선 순서는 그대로다.
    """
    out = []
    for block in doc.blocks:
        if isinstance(block, model.Table):
            out.append(block)
            continue
        floating = [item for item in block.inlines
                    if isinstance(item, model.Image) and item.floating]
        if not floating or len(block.inlines) == len(floating):
            # 떠 있는 것이 없거나 이미 그것만 있는 문단은 옮길 이유가 없다.
            out.append(block)
            continue
        kept = tuple(item for item in block.inlines if item not in floating)
        out.append(dataclasses.replace(block, inlines=kept))
        out.extend(dataclasses.replace(block, inlines=(image,))
                   for image in floating)
    return dataclasses.replace(doc, blocks=tuple(out))
