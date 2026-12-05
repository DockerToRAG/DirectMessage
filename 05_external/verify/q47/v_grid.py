# -*- coding: utf-8 -*-
"""Q-47 검증 — **제품을 import 하지 않는** 독립 구현으로 두 읽기를 견준다.

    python3 05_external/verify/q47/v_grid.py [목록파일]

목록을 주지 않으면 `05_external/results/Q22_paths.txt` 를 읽는다.

## 무엇을 재는가

표마다 **선언 읽기**(`row.cells[col]` · `max(len(row.cells))`)와 **격자
읽기**(정규형 격자의 열 `c` 를 덮은 원점 셀 · 격자 폭)의 답을 따로 내고
견준다. 둘 다 여기서 **OOXML 을 직접 파싱해** 만든다 — `word2md` 와
`04_check` 를 import 하지 않는다.

## 세 갈래를 모두 센다 (AGENTS §6.6)

표마다의 판정은 불리언·정수이므로 글자 횟수가 아니지만, **양쪽으로** 센다.

    선언만 참        격자 읽기로 바꾸면 **없어지는** 발화
    양쪽 참          그대로
    격자만 참        격자 읽기로 바꾸면 **생기는** 발화

한 갈래가 0 이어도 칸을 비우지 않는다.

`header_row` 문(3)은 **두 읽기가 공유하고 이 과업이 건드리지 않았으므로**
여기서는 걸지 않는다 — 걸지 않은 답(raw)이 같으면 걸은 답도 같다.
"""

from __future__ import annotations

import collections
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
WP = ("{http://schemas.openxmlformats.org/drawingml/2006/"
      "wordprocessingDrawing}")
PKG = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DOC_TYPE = ("http://schemas.openxmlformats.org/officeDocument/2006/"
            "relationships/officeDocument")

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))


# ── OOXML 읽기 ────────────────────────────────────────────────────────────
def _main_part(zf: zipfile.ZipFile) -> str:
    """주 문서 파트의 묶음 내 경로. `_rels/.rels` 의 선언을 쓴다."""
    with zf.open("_rels/.rels") as handle:
        root = ET.parse(handle).getroot()
    for rel in root:
        if rel.get("Type") == DOC_TYPE:
            target = rel.get("Target", "")
            return target[1:] if target.startswith("/") else target
    return "word/document.xml"


def _int(node, key: str) -> int:
    if node is None:
        return 0
    try:
        return int(node.get(W + key) or "0")
    except (TypeError, ValueError):
        return 0


def _rows(node):
    """`w:tr` 을 거둔다. `w:sdt` 로 감싸인 행도 꺼낸다."""
    out = []
    for child in node:
        if child.tag == W + "tr":
            out.append(child)
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                out.extend(_rows(content))
    return out


def _cells(row):
    """`w:tc` 를 거둔다. `w:sdt` 로 감싸인 칸도 꺼낸다."""
    out = []
    for child in row:
        if child.tag == W + "tc":
            out.append(child)
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            if content is not None:
                out.extend(_cells(content))
    return out


def _span(cell) -> int:
    return max(_int(cell.find(W + "tcPr/" + W + "gridSpan"), "val") or 1, 1)


def _v_merge(cell) -> str:
    node = cell.find(W + "tcPr/" + W + "vMerge")
    if node is None:
        return ""
    return node.get(W + "val") or "continue"


def _h_merge(cell) -> str:
    node = cell.find(W + "tcPr/" + W + "hMerge")
    if node is None:
        return ""
    return node.get(W + "val") or "continue"


def _text(cell) -> str:
    """칸의 글자. `w:t` 와 `w:tab` 만 센다 — 중첩 표 안도 본다."""
    out = []
    for node in cell.iter():
        if node.tag == W + "t":
            out.append(node.text or "")
        elif node.tag == W + "tab":
            out.append("\t")
    return "".join(out)


def _picture(cell) -> bool:
    """칸에 그림·차트가 있는가. **중첩 표 안은 보지 않는다.**

    `w:drawing` 하나가 `Drawing` 또는 `Chart` 가 된다. `wp:inline` 도
    `wp:anchor` 도 아닌 `w:drawing` 은 인라인이 되지 않으므로 뺀다.
    """
    nested = set()
    for table in cell.iter(W + "tbl"):
        for node in table.iter():
            nested.add(id(node))
    for node in cell.iter(W + "drawing"):
        if id(node) in nested:
            continue
        if node.find(WP + "inline") is not None:
            return True
        if node.find(WP + "anchor") is not None:
            return True
    return False


# ── 두 읽기 ──────────────────────────────────────────────────────────────
class Table:
    """표 하나. **두 읽기를 나란히 들고 있는다.**"""

    def __init__(self, node) -> None:
        self.rows = _rows(node)
        self.cells = [_cells(row) for row in self.rows]
        self.grid_cols = len(node.findall(W + "tblGrid/" + W + "gridCol"))
        self.decl_width = max((len(one) for one in self.cells), default=0)
        self._build()

    def _build(self) -> None:
        """정규형 격자. `canon.build_cells` 와 **같은 규칙을 다시 적는다.**"""
        width = self.grid_cols
        extent = 0
        for index, row in enumerate(self.rows):
            pr = row.find(W + "trPr")
            before = _int(pr.find(W + "gridBefore") if pr is not None
                          else None, "val")
            after = _int(pr.find(W + "gridAfter") if pr is not None
                         else None, "val")
            extent = max(extent, before
                         + sum(_span(c) for c in self.cells[index]) + after)
        if width == 0:
            width = extent
        elif extent > width:
            width = extent
        self.grid_width = width

        self.out = [[True] * width for _ in self.rows]      # 행 밖(`·`)인가
        self.origin = [[None] * width for _ in self.rows]
        self.map = {}
        for r, row in enumerate(self.rows):
            pr = row.find(W + "trPr")
            before = _int(pr.find(W + "gridBefore") if pr is not None
                          else None, "val")
            cursor = before
            prev = None
            for cell in self.cells[r]:
                wide = _span(cell)
                kind = _h_merge(cell)
                start = cursor
                for step in range(wide):
                    column = cursor + step
                    if column >= width:
                        break
                    self.out[r][column] = False
                    if _v_merge(cell) == "continue" and r > 0:
                        self.origin[r][column] = self.origin[r - 1][column]
                    elif step > 0 or (kind == "continue" and prev is not None):
                        self.origin[r][column] = (prev if step == 0
                                                  else (r, start))
                    else:
                        self.origin[r][column] = (r, column)
                        self.map[(r, column)] = cell
                if kind != "continue" or prev is None:
                    prev = self.origin[r][start] if start < width else None
                cursor += wide

    # 선언 읽기
    def decl_cell(self, row: int, col: int):
        cells = self.cells[row]
        return cells[col] if col < len(cells) else None

    # 격자 읽기
    def grid_cell(self, row: int, col: int):
        if col >= self.grid_width or self.out[row][col]:
            return None
        base = self.origin[row][col]
        return None if base is None else self.map.get(base)


def _wordy(text: str) -> bool:
    return any(unicodedata.category(ch)[0] in ("L", "N") for ch in text)


def _separator(text: str) -> bool:
    body = text.strip()
    return bool(body) and not _wordy(body)


def _is_separator_column(table: Table, col: int, get, width: int) -> bool:
    if col == 0 or col >= width:
        return False
    filled = False
    for row in range(len(table.rows)):
        here = (_text(get(row, col)).strip()
                if get(row, col) is not None else "")
        left = (_text(get(row, col - 1)).strip()
                if get(row, col - 1) is not None else "")
        if bool(here) != bool(left):
            return False
        if here:
            if not _separator(here):
                return False
            filled = True
    return filled


def separator_column(table: Table, get, width: int):
    """구분자 열 번호. **문(3) `header_row` 는 걸지 않는다** (두 읽기 공통)."""
    if width < 3:
        return None
    for col in range(1, width - 1):
        if not _is_separator_column(table, col, get, width):
            continue
        if _is_separator_column(table, col - 1, get, width) \
                or _is_separator_column(table, col + 1, get, width):
            continue
        return col
    return None


def all_columns_have_picture(table: Table, get, width: int) -> bool:
    if not width:
        return False
    for col in range(width):
        if not any(get(row, col) is not None and _picture(get(row, col))
                   for row in range(len(table.rows))):
            return False
    return True


# ── 몸통 ────────────────────────────────────────────────────────────────
def main(argv) -> int:
    listing = (argv[0] if argv else
               os.path.join(ROOT, "05_external", "results", "Q22_paths.txt"))
    with open(listing, encoding="utf-8") as handle:
        rel = [line.strip() for line in handle if line.strip()]

    tally = collections.Counter()
    lines = []
    for name in rel:
        path = os.path.join(ROOT, name)
        try:
            with zipfile.ZipFile(path) as zf:
                part = _main_part(zf)
                with zf.open(part) as handle:
                    root = ET.parse(handle).getroot()
        except BaseException as exc:                        # noqa: BLE001
            tally["읽지 못한 문서"] += 1
            lines.append("%s — 열지 못했다 (%s)" % (name, type(exc).__name__))
            continue
        tally["문서"] += 1
        body = root.find(W + "body")
        if body is None:
            tally["body 가 없는 문서"] += 1
            continue
        for index, node in enumerate(body.iter(W + "tbl")):
            table = Table(node)
            tally["표"] += 1
            if table.decl_width != table.grid_width:
                tally["두 폭이 다른 표"] += 1

            # 셀 지도 대조 — **같은 칸을 집는가**
            span = max(table.decl_width, table.grid_width)
            gap = 0
            for r in range(len(table.rows)):
                for c in range(span):
                    if table.decl_cell(r, c) is not table.grid_cell(r, c):
                        gap += 1
            if gap:
                tally["셀 지도가 다른 표"] += 1

            sep_d = separator_column(table, table.decl_cell, table.decl_width)
            sep_g = separator_column(table, table.grid_cell, table.grid_width)
            pic_d = all_columns_have_picture(table, table.decl_cell,
                                             table.decl_width)
            pic_g = all_columns_have_picture(table, table.grid_cell,
                                             table.grid_width)

            if sep_d is not None:
                tally["구분자 열 — 선언"] += 1
            if sep_g is not None:
                tally["구분자 열 — 격자"] += 1
            if sep_d is not None and sep_g is not None:
                tally["구분자 열 — 양쪽"] += 1
            if pic_d:
                tally["모든 열에 그림 — 선언"] += 1
            if pic_g:
                tally["모든 열에 그림 — 격자"] += 1
            if pic_d and pic_g:
                tally["모든 열에 그림 — 양쪽"] += 1

            if sep_d != sep_g or pic_d != pic_g:
                tally["답이 갈린 표"] += 1
                lines.append(
                    "%s tbl#%d — 구분자 %s/%s · 그림 %s/%s · 폭 %d/%d"
                    % (name, index, sep_d, sep_g, pic_d, pic_g,
                       table.decl_width, table.grid_width))
            if gap:
                lines.append("%s tbl#%d — 셀 지도 어긋남 %d칸 (폭 %d/%d)"
                             % (name, index, gap, table.decl_width,
                                table.grid_width))

    for key in ("문서", "읽지 못한 문서", "body 가 없는 문서", "표",
                "두 폭이 다른 표", "셀 지도가 다른 표", "답이 갈린 표"):
        print("%-22s %d" % (key, tally[key]))
    print()
    print("── 발화의 세 갈래 (선언만 / 양쪽 / 격자만) ──")
    for key in ("구분자 열", "모든 열에 그림"):
        both = tally["%s — 양쪽" % key]
        print("   %-16s 선언만 %d · 양쪽 %d · 격자만 %d"
              % (key, tally["%s — 선언" % key] - both, both,
                 tally["%s — 격자" % key] - both))
    print()
    for line in sorted(lines)[:200]:
        print("   " + line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
