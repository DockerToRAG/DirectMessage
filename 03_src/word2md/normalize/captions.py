"""패스 4·5·6 — 캡션의 위치·서식·복제.

셋을 한 모듈에 두는 이유는 `Paragraph.caption` 을 공유하기 때문이다. 패스 4 가
표시하고 패스 5·6 이 읽는다. 검출 정규식도 한 곳에만 둔다 — 같은 정규식을 두
곳에 두면 한쪽만 고치는 사고가 난다.
"""

from __future__ import annotations

import dataclasses
import re

from .. import model
from .tree import map_blocks

# 캡션 표시 값. 패스 5(서식)와 패스 6(alt 복제)이 읽는다.
CAPTION_TABLE = "table"
CAPTION_FIGURE = "figure"

# 캡션 판정. 번호가 반드시 있어야 한다 — `표의 단위는...` 같은 본문을 캡션으로
# 잡으면 표 직후 본문이 전부 캡션이 된다.
_TABLE_CAPTION = re.compile(r"^표\s*\d")
_FIGURE_CAPTION = re.compile(r"^그림\s*\d")


def _is_table(block) -> bool:
    return isinstance(block, model.Table)


def _is_table_caption(block) -> bool:
    return (isinstance(block, model.Paragraph)
            and bool(_TABLE_CAPTION.match(block.text.strip())))


def _caption_runs(blocks):
    """연속한 표 캡션 문단의 구간을 `(시작, 끝)` 으로 돌려준다. 끝은 포함이다.

    캡션 **하나**씩 보면 안 된다. 첫 캡션이 옮겨지면서 둘째 캡션이 표와 새로
    이웃이 되므로, 적용할수록 결과가 달라진다 (RQ-NM-10b).
    """
    index = 0
    while index < len(blocks):
        if not _is_table_caption(blocks[index]):
            index += 1
            continue
        start = index
        while index + 1 < len(blocks) and _is_table_caption(blocks[index + 1]):
            index += 1
        yield (start, index)
        index += 1


def normalize_table_captions(doc: model.Document) -> model.Document:
    """패스 4 — 표 캡션을 식별해 표시하고, 아래에 있으면 위로 옮긴다 (F15).

    옮기는 자리는 직전 **연속 표 묶음의 맨 앞**이다. 픽스처의
    `표 4 및 표 5. 저온 및 고온 특성` 이 표 6 아래에서 두 표를 함께 가리키므로,
    직전 표 하나만 보고 옮기면 표 5 와 표 6 사이에 끼어 버린다 (결정 D-07).
    단독 표인 표 2 도 같은 규칙으로 처리된다.

    양쪽이 표인 캡션은 옮기지 않는다 — 이미 어떤 표의 위이기 때문이다.

    판정 단위는 캡션 하나가 아니라 **연속한 캡션 구간**이다 (RQ-NM-10b). 표 하나
    아래에 캡션이 둘이면 하나씩 보는 구현은 첫 캡션만 옮기고, 그 바람에 둘째
    캡션이 표와 새로 이웃이 되어 다음 적용에서 또 옮겨진다. 구간으로 보면 한 번에
    끝나고, 이미 위에 있는 연속 캡션도 전부 표시를 받는다.

    아래쪽 구간이 가는 자리는 표 묶음의 **시작 지점**이다. 그래야 위쪽에 이미
    캡션이 있을 때 아래쪽이 그 뒤에 붙는다.

    서식(굵게)은 패스 5 소관이다. 여기서는 `caption` 표시만 남긴다.
    """
    blocks = list(doc.blocks)
    mark = set()                       # 제자리에서 표시만 받는 캡션. 옮기는
                                       # 쪽은 끼워넣을 때 바로 표시한다.
    moves = {}                         # 끼워넣을 자리 -> 캡션 구간
    skip = set()                       # 원래 자리에서 빠지는 캡션
    for start, end in _caption_runs(blocks):
        after_is_table = end + 1 < len(blocks) and _is_table(blocks[end + 1])
        before_is_table = start > 0 and _is_table(blocks[start - 1])
        if after_is_table:
            mark.update(range(start, end + 1))
        elif before_is_table:
            group = start - 1
            while group > 0 and _is_table(blocks[group - 1]):
                group -= 1
            moves[group] = (start, end)
            skip.update(range(start, end + 1))

    def marked(block: model.Paragraph) -> model.Paragraph:
        return dataclasses.replace(block, caption=CAPTION_TABLE)

    out = []
    for index, block in enumerate(blocks):
        if index in moves:
            first, last = moves[index]
            out.extend(marked(blocks[position])
                       for position in range(first, last + 1))
        if index in skip:
            continue
        out.append(marked(block) if index in mark else block)
    return dataclasses.replace(doc, blocks=tuple(out))


def format_table_captions(doc: model.Document) -> model.Document:
    """패스 5 — 표 캡션에 굵게를 켜고 기울임을 끈다 (F14).

    실측: 픽스처의 캡션 8개가 전부 원문에서 기울임이다. 규약은 표 캡션을
    `**굵게**`, 그림 캡션을 `*기울임*` 으로 적으므로 표 캡션만 뒤집는다.

    패스 4 가 남긴 `caption` 표시를 읽는다. 검출을 다시 하지 않는 것이 요점이다 —
    같은 정규식을 두 곳에 두면 한쪽만 고치는 사고가 난다.
    """
    def reformat(para: model.Paragraph) -> model.Paragraph:
        if para.caption != CAPTION_TABLE:
            return para
        inlines = tuple(
            dataclasses.replace(item, bold=True, italic=False)
            if isinstance(item, model.Run) else item
            for item in para.inlines)
        return dataclasses.replace(para, inlines=inlines)

    return dataclasses.replace(doc, blocks=map_blocks(doc.blocks, reformat))


def copy_figure_captions(doc: model.Document) -> model.Document:
    """패스 6 — 그림 캡션을 직전 이미지의 대체 텍스트로 복제한다 (F22).

    캡션 문단은 그대로 남긴다. 규약이 "`alt` 로 복제 + 이미지 바로 아래 이탤릭
    문단으로 유지"이므로 이동이 아니라 복제다.

    이미지가 **하나뿐인** 문단만 다룬다. 한 문단에 둘 이상이면 어느 쪽의 캡션인지
    명세에 없어 건드리지 않는다 (보고 대상).

    패스 3 뒤에 와야 한다 — 그래야 평탄화된 그림 3·4 도 같은 규칙을 받는다.

    **패스 9 뒤에도 와야 한다.** 복제는 캡션 문단의 텍스트를 그대로 가져가므로
    정규화보다 먼저 돌면 `alt` 에 `U+2212` 와 스마트 따옴표가 영구히 남는다 —
    원본은 정규화되고 사본은 안 되는 셈이다. `alt` 는 문단이 아니라 인라인의
    필드여서 패스 9 가 따로 들러 주지 않는다.
    """
    blocks = list(doc.blocks)
    out = list(blocks)
    for index, block in enumerate(blocks[:-1]):
        if not isinstance(block, model.Paragraph):
            continue
        images = [item for item in block.inlines
                  if isinstance(item, model.Image)]
        if len(images) != 1 or images[0].alt:
            continue
        follower = blocks[index + 1]
        if not isinstance(follower, model.Paragraph):
            continue
        text = follower.text.strip()
        if not _FIGURE_CAPTION.match(text):
            continue
        out[index] = dataclasses.replace(block, inlines=tuple(
            dataclasses.replace(item, alt=text)
            if isinstance(item, model.Image) else item
            for item in block.inlines))
        out[index + 1] = dataclasses.replace(follower, caption=CAPTION_FIGURE)
    return dataclasses.replace(doc, blocks=tuple(out))
