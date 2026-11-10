"""IR → 마크다운 직렬화.

작성기는 구조를 바꾸지 않는다 (AGENTS.md 4). 정규화가 끝난 IR 이 들어온다고 보고
들어온 것을 그대로 쓴다.

RAG 전처리기의 출력이므로 청킹·임베딩에 유리한 형태를 지킨다. 기존 엔진 3종이
틀린 지점을 금지 조건으로 둔다.

  - HTML `<img>` 를 쓰지 않는다 (pandoc 은 절대 경로까지 노출했다)
  - 문단을 열 너비로 강제 줄바꿈하지 않는다 (pandoc 은 72열에서 쪼갰다)
  - 이스케이프를 최소화한다. 표 셀의 `|` 만 처리한다 (AnyDoc 은 `\\[1]` 을 냈다)

`Paragraph.caption` 은 읽지 않는다. 캡션 표시는 패스가 쓰는 구조 정보이고, 굵게·
기울임은 런 서식(`bold`/`italic`)으로 들어온다. 둘을 다 보면 `**` 가 두 번 붙는다.

강조를 **지우는** 판단도 하지 않는다. `#`·`>`·표 구분행이 이미 표시하는 강조의
제거는 패스 10(RQ-NM-11) 소관이다. 작성기는 IR 의 `bold`/`italic` 을 그대로 쓴다.
"""

from __future__ import annotations

import dataclasses
from typing import List, Tuple

from . import model

BOLD = "**"
ITALIC = "*"
MONO = "`"

# 이미지 표기. 표준 마크다운 `![alt](src)` 가 아니라 하류 RAG 파이프라인의 입력
# 규격을 따른다 (사용자 결정 2026-11-09). 경로가 위치 정보를 들고 있다.
IMAGE_TOKEN = '[img(src="%s")]'

# 셀 안의 표를 한 줄로 평탄화할 때 쓰는 구분자. 파이프를 쓰지 않는다 — 바깥 표의
# 칸 구분과 섞여 표가 깨진다.
NESTED_CELL_JOIN = " / "
NESTED_ROW_JOIN = " ; "

# 표 구분행 기호. 지정이 없거나 열 안에서 엇갈리면 기본값을 쓴다.
ALIGN_MARKS = {"center": ":---:", "left": ":---", "right": "---:"}
DEFAULT_ALIGN = "---"

# YAML 에서 수로 읽히면 안 되는 필드. golden 이 `revision: "1.2"` 로 적는다.
QUOTED_META = ("revision",)


def _merged(inlines: Tuple[model.Inline, ...]) -> List[model.Inline]:
    """인접한 같은 서식의 런을 합친다.

    워드는 같은 서식인데도 런을 임의로 쪼갠다. 합치지 않으면
    `**SAT****-EDGE-100**` 처럼 나온다. 병합 판정은 `Run.merge_key` 가 하며 그
    키에 링크가 들어 있다 — 빠뜨리면 링크 런이 앞뒤 평문에 흡수되어 하이퍼링크가
    사라진다.
    """
    out: List[model.Inline] = []
    for item in inlines:
        if (isinstance(item, model.Run) and out
                and isinstance(out[-1], model.Run)
                and out[-1].merge_key == item.merge_key):
            out[-1] = dataclasses.replace(out[-1], text=out[-1].text + item.text)
        else:
            out.append(item)
    return out


def _inline(item: model.Inline) -> str:
    """런 또는 이미지 하나를 마크다운으로."""
    if isinstance(item, model.Image):
        # 하류 RAG 파이프라인의 입력 규격이 이 꼴이다 (사용자 결정 2026-11-09).
        # `alt` 는 토큰에 넣지 않는다 — 캡션은 패스 6 이 이미지 **바로 뒤** 문단으로
        # 남겨 두므로 인접 블록이 그 역할을 한다. 경로가 없어도 토큰은 남긴다:
        # 지우면 그림이 있었다는 사실이 조용히 사라진다.
        return IMAGE_TOKEN % item.src
    text = item.text
    if not text:
        return ""
    # 등폭을 가장 안쪽에 둔다. 백틱 안의 `**` 는 강조가 아니라 글자가 된다.
    if item.mono:
        text = MONO + text + MONO
    if item.italic:
        text = ITALIC + text + ITALIC
    if item.bold:
        text = BOLD + text + BOLD
    if item.link:
        text = "[%s](%s)" % (text, item.link)
    return text


def _body(para: model.Paragraph) -> str:
    return "".join(_inline(item) for item in _merged(para.inlines))


def _paragraph(para: model.Paragraph) -> str:
    """문단 하나. 내용이 없으면 빈 문자열(직렬화에서 빠진다)."""
    body = _body(para)
    if not body.strip():
        return ""
    if para.level:
        return "#" * para.level + " " + body.strip()
    if para.quote:
        return "> " + body.strip()
    # 뒤쪽 공백은 마크다운에서 강제 줄바꿈이 되므로 떼어낸다. 앞쪽 공백 축약은
    # 정규화(RQ-NM-09) 소관이라 건드리지 않는다.
    return body.rstrip()


def _list(items: List[model.Paragraph]) -> str:
    """tight list — 항목 사이에 빈 줄을 넣지 않는다.

    번호는 새로 생성한다. 원문 본문에 번호 문자가 들어 있지 않기 때문이다.
    """
    lines = []
    for number, para in enumerate(items, start=1):
        marker = "%d. " % number if para.ordered else "- "
        lines.append(marker + _body(para).strip())
    return "\n".join(lines)


def _flatten_nested(table: model.Table) -> str:
    """셀 안의 표를 한 줄로 평탄화한다 (RQ-WR-12).

    GFM 파이프 표에는 중첩 문법이 없다. 그냥 버리면 **조용한 데이터 손실**이고,
    "작성기는 구조를 바꾸지 않는다"(AGENTS.md 4)는 원칙에도 어긋난다 — 버리는 것은
    구조 변경 중에서도 가장 거친 쪽이다.

    복원이 아니라 보존이 목표다. 구분자로 행·열 경계를 남기는 것이 요점이다 —
    그냥 이어 붙이면 `보어 120` 과 `외경 210` 이 섞여 키와 값의 짝이 깨진다.

    바깥으로 들어내 표로 되살리는 것은 블록 순서를 바꾸므로 패스 소관이다.
    """
    rows = []
    for row in table.rows:
        cells = [text for text in (_cell_inner(cell) for cell in row) if text]
        if cells:
            rows.append(NESTED_CELL_JOIN.join(cells))
    return NESTED_ROW_JOIN.join(rows)


def _cell_inner(cell: model.Cell) -> str:
    """셀 내용을 한 줄로. 표 안에서 줄바꿈하면 표가 깨진다.

    파이프 이스케이프는 하지 않는다 — 평탄화가 재귀하므로 안쪽에서도 이스케이프하면
    `\\|` 가 된다. 호출자가 마지막에 한 번만 한다.
    """
    parts = []
    for block in cell.blocks:
        if isinstance(block, model.Table):
            parts.append(_flatten_nested(block))
        elif isinstance(block, model.Paragraph):
            parts.append(_body(block).strip())
    return " ".join(part for part in parts if part)


def _cell_text(cell: model.Cell) -> str:
    return _cell_inner(cell).replace("|", r"\|")


def _column_aligns(table: model.Table) -> List[str]:
    """열별 정렬. 열의 모든 셀이 같을 때만 그 값을 쓴다.

    OOXML 에는 셀 정렬이라는 것이 없다 — 셀 안 문단의 `w:jc` 다. 실측상 이
    픽스처는 전 열이 균일하므로 모호함이 없고, 엇갈리는 경우는 명세에 없어
    기본값으로 떨군다.
    """
    cols = max((len(row) for row in table.rows), default=0)
    out = []
    for index in range(cols):
        found = set()
        for row in table.rows:
            if index >= len(row):
                continue
            for block in row[index].blocks:
                if isinstance(block, model.Paragraph):
                    found.add(block.align)
        out.append(found.pop() if len(found) == 1 else "")
    return out


def _row(cells: List[str], width: int) -> str:
    padded = list(cells) + [""] * (width - len(cells))
    return "| " + " | ".join(padded) + " |"


def _table(table: model.Table) -> str:
    """GFM 파이프 표. 첫 행을 헤더로 보고 구분행을 넣는다.

    헤더 행의 균일한 강조 제거는 패스 10(RQ-NM-11) 소관이다.
    """
    if not table.rows:
        return ""
    rows = [[_cell_text(cell) for cell in row] for row in table.rows]
    width = max(len(row) for row in rows)
    aligns = _column_aligns(table) + [""] * width
    marks = [ALIGN_MARKS.get(align, DEFAULT_ALIGN) for align in aligns[:width]]
    lines = [_row(rows[0], width), "| " + " | ".join(marks) + " |"]
    lines.extend(_row(row, width) for row in rows[1:])
    return "\n".join(lines)


def _rendered_blocks(blocks: Tuple[model.Block, ...]) -> List[str]:
    """블록을 순서대로 직렬화한다. 같은 `list_id` 가 이어지면 한 목록으로 묶는다.

    OOXML 에도 마크다운에도 목록 컨테이너가 없다. 목록은 같은 번호 정의를 쓰는
    문단이 이어지는 것에서 생기는 성질이므로 여기서 묶는다.
    """
    out: List[str] = []
    index = 0
    while index < len(blocks):
        block = blocks[index]
        if isinstance(block, model.Paragraph) and block.list_id:
            list_id = block.list_id
            group: List[model.Paragraph] = []
            while (index < len(blocks)
                   and isinstance(blocks[index], model.Paragraph)
                   and blocks[index].list_id == list_id):
                group.append(blocks[index])
                index += 1
            rendered = _list(group)
            if rendered.strip():
                out.append(rendered)
            continue
        rendered = (_table(block) if isinstance(block, model.Table)
                    else _paragraph(block))
        if rendered:
            out.append(rendered)
        index += 1
    return out


def _frontmatter(meta: model.Meta) -> str:
    """선언 순서가 그대로 출력 순서다. 값이 없는 키는 쓰지 않는다."""
    lines = []
    for field in dataclasses.fields(meta):
        value = getattr(meta, field.name)
        if not value:
            continue
        if field.name in QUOTED_META:
            value = '"%s"' % value
        lines.append("%s: %s" % (field.name, value))
    if not lines:
        return ""
    return "---\n" + "\n".join(lines) + "\n---"


def write(doc: model.Document) -> str:
    """IR 을 마크다운 문자열로. UTF-8 로 쓰고 줄바꿈은 LF, 끝에 개행 1개."""
    parts = []
    front = _frontmatter(doc.meta)
    if front:
        parts.append(front)
    parts.extend(_rendered_blocks(doc.blocks))
    if not parts:
        return ""
    return "\n\n".join(parts) + "\n"
