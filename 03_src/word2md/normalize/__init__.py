"""IR 정규화 패스.

각 패스는 `Document -> Document` 순수 함수이고 정책 하나만 담당한다
(AGENTS.md 4). 패스는 IR 만 보므로 `styles.py` 같은 조회 모듈을 다시 부르지
않는다 — 판정에 필요한 재료는 리더가 IR 에 증거로 담아 둔다.

**실행 순서는 이 파일의 `PASSES` 한 곳에만 있다.** 패스 모듈은 서로를 부르지
않으므로, 순서를 바꿀 때 고칠 곳이 여기뿐이다. `apply(doc, passes=...)` 로
개별로 끌 수 있다.

docstring 의 "패스 N" 은 **식별자**이고 실행 위치가 아니다. 순서를 바꿀 때마다
번호를 다시 매기면 지난 보고서와 요구사항 문서의 참조가 전부 틀어지므로, 번호는
패스에 붙여 두고 실행 위치는 `PASSES` 만 본다.

모듈 분리는 정책 영역 기준이다. 캡션 3개(패스 4·5·6)는 `Paragraph.caption` 을
공유하므로 한 모듈에 있고, 패스 1·2 는 앞이 비운 것을 뒤가 치우므로 한 모듈에
있다. `tree.py` 는 패스가 공유하는 블록 순회이고 여기서 다시 내보내지 않는다.
"""

from __future__ import annotations

from typing import Callable, Iterable, Tuple

from .. import model
from .captions import (CAPTION_FIGURE, CAPTION_TABLE, copy_figure_captions,
                       format_table_captions, normalize_table_captions)
from .characters import normalize_characters
from .cleanup import remove_blank_paragraphs, remove_page_breaks
from .emphasis import drop_structural_emphasis
from .headings import (MAX_LEVEL, TITLE_LEVEL, detect_heading_numbering,
                       detect_headings, normalize_heading_levels)
from .images import (DECORATIVE_PX, lift_floating_images,
                     remove_decorative_images)
from .layout import (LAYOUT_GRID, LAYOUT_KEYVALUE, classify_tables,
                     flatten_layout_tables, unwrap_degenerate_tables)
from .math import DISPLAY_FENCE, INLINE_FENCE, translate_math
from .merges import expand_merged_cells
from .nested import hoist_nested_tables
from .quotes import promote_quotes

__all__ = [
    "CAPTION_FIGURE",
    "CAPTION_TABLE",
    "DECORATIVE_PX",
    "LAYOUT_GRID",
    "LAYOUT_KEYVALUE",
    "DISPLAY_FENCE",
    "INLINE_FENCE",
    "MAX_LEVEL",
    "PASSES",
    "TITLE_LEVEL",
    "apply",
    "classify_tables",
    "copy_figure_captions",
    "detect_heading_numbering",
    "detect_headings",
    "drop_structural_emphasis",
    "expand_merged_cells",
    "flatten_layout_tables",
    "format_table_captions",
    "hoist_nested_tables",
    "lift_floating_images",
    "normalize_characters",
    "normalize_heading_levels",
    "normalize_table_captions",
    "promote_quotes",
    "remove_blank_paragraphs",
    "remove_decorative_images",
    "remove_page_breaks",
    "translate_math",
    "unwrap_degenerate_tables",
]

# 패스 실행 순서. 한 곳에 고정한다 (AGENTS.md 4).
#
# 주석의 번호는 패스의 식별자다. 실행 위치와 번호가 어긋나는 세 자리는 각
# 패스의 docstring 에 사유를 적어 두었다.
PASSES: Tuple[Callable[[model.Document], model.Document], ...] = (
    detect_headings,            # 0
    remove_page_breaks,         # 1
    remove_blank_paragraphs,    # 2
    unwrap_degenerate_tables,   # 14 — 선언된 셀이 하나인 표를 펼치기 전에 벗긴다
    classify_tables,            # 17 — 격자 점유가 패스 12 에서 사라지므로 그 앞이다
    flatten_layout_tables,      # 3 — 패스 12 가 전폭 셀을 복제하기 전에 해체한다
    expand_merged_cells,        # 12 — 뒤 패스와 작성기가 직사각형 격자를 전제한다
    normalize_heading_levels,   # 11 — 평탄화로 올라온 헤딩까지 보고 기준을 잡는다
    detect_heading_numbering,   # 18 — 번호는 절대 깊이이므로 재기준화 뒤에 매긴다
    remove_decorative_images,   # 7
    promote_quotes,             # 8
    normalize_characters,       # 9
    translate_math,             # 13 — 패스 9 가 LaTeX 공백을 깎지 못하게 뒤에 둔다
    remove_blank_paragraphs,    # 2 재실행 — 패스 7·9 가 비운 문단을 치운다
    normalize_table_captions,   # 4 — 인접성이 확정된 뒤에 본다 (RQ-NM-10a)
    format_table_captions,      # 5
    lift_floating_images,       # 16 — 패스 6 이 캡션을 알아볼 수 있게 먼저 들어낸다
    copy_figure_captions,       # 6 — 정규화가 끝난 캡션을 `alt` 로 복제한다
    hoist_nested_tables,        # 15 — 부모 캡션 뒤, 패스 10 앞이어야 한다
    drop_structural_emphasis,   # 10
)


def apply(doc: model.Document, passes: Iterable = PASSES) -> model.Document:
    """패스를 순서대로 적용한다.

    `passes` 를 줄여 주면 개별로 끌 수 있다. 패스를 하나씩 켜며 하네스 점수가
    오르는지 확인하는 용도다.
    """
    for run_pass in passes:
        doc = run_pass(doc)
    return doc
