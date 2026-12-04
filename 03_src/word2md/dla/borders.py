# -*- coding: utf-8 -*-
"""격자선의 **테두리 층**. 층을 겹치고 충돌을 푼다 (D-90).

측정 도구 `05_external/tools/blayer.py` 에만 있던 로직을 제품으로 옮긴
것이다 (사용자 결정 2026-12-04). 표 풀기 정책이 "보이는 선이 하나도
없다" 를 조건으로 삼으면서 제품이 그 판정을 해야 했다.

**측정 도구는 독립 기준으로 남는다.** 두 구현이 677표 전부에서 "보이는
선 유무" 와 "머리 서식 켜짐" 에 일치하는지 `04_check/borders.py` 가
대조한다 — 한쪽을 다른 쪽에서 import 하면 그 대조가 뜻을 잃는다.

## 선은 칸의 변이 아니라 **격자선의 구간**이다

    가로 H(r, c)   행 r-1 과 행 r 사이, 열 c 위.  r = 0 위 끝 · r = n 아래 끝
    세로 V(r, c)   열 c-1 과 열 c 사이, 행 r 안.  c = 0 왼 끝 · c = m 오른 끝

구간 값은 셋이다 — `선` · `없음`(`none`·`nil`·선언 없음) · `병합 안쪽`
(`gridSpan`·`vMerge` 로 덮인 영역의 내부 · 구간 자체가 없다).

## 층 넷 — 뒤가 앞을 덮는다

    ① 표 스타일 전체       w:style/w:tblPr/w:tblBorders (basedOn 사슬)
    ② 표 스타일 조건부     w:tblStylePr — `w:tblLook` 이 켜 둔 종류만
    ③ 표의 직접 지정       w:tblBorders (insideH·insideV 포함)
    ④ 칸의 직접 지정       w:tcBorders

②의 종류 순서는 **ECMA-376** 이 정한 우선이다 (외부 표준 근거).

## 충돌 해소는 `02_docs/spec/borders.md` 가 정한다 (D-60)

    §2   w:tblCellSpacing ≠ 0  →  충돌이 없다. 둘 다 표시한다
    §3-1 `none` 은 맞은편에 양보하고 `nil` 은 맞은편을 **지운다**
    §3-2 가중치 = 굵기(1/8 pt) × 선 번호. `dotted`·`dashed` 는 1
    §3-3 가중치가 같으면 선 종류 순서
    §3-4 종류도 같으면 색이 어두운 쪽 (R+B+2G → B+2G → G)
    §3-5 뜻이 같으면 **뒤의 층**(칸 쪽)
"""

from __future__ import annotations

import dataclasses
from typing import Dict, Optional, Tuple

from .. import canon as _canon
from .. import ir0

SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
BLANK = ("none", "nil", "")
LINE, NONE, INSIDE = "선", "없음", "병합 안쪽"

# `borders.md` §3-2·§3-3 의 표. **번호 4~7 은 적지 않는다** —
# `dotted`·`dashed` 가 그 구간이지만 둘은 가중치가 1 로 고정이라 번호가
# 쓰이지 않고, 남는 두 자리를 추측으로 메우지 않는다
FLAT = ("dotted", "dashed")
NUMBER = {"single": 1, "thick": 2, "double": 3,
          "dotDash": 8, "dotDotDash": 9, "triple": 10,
          "thinThickSmallGap": 11, "thickThinSmallGap": 12,
          "thinThickThinSmallGap": 13, "thinThickMediumGap": 14,
          "thickThinMediumGap": 15, "thinThickThinMediumGap": 16,
          "thinThickLargeGap": 17, "thickThinLargeGap": 18,
          "thinThickThinLargeGap": 19, "wave": 20, "doubleWave": 21,
          "dashSmallGap": 22, "dashDotStroked": 23, "threeDEmboss": 24,
          "threeDEngrave": 25, "outset": 26, "inset": 27}
ORDER = ("single", "thick", "double", "dotted", "dashed", "dotDash",
         "dotDotDash", "triple", "thinThickSmallGap", "thickThinSmallGap",
         "thinThickThinSmallGap", "thinThickMediumGap",
         "thickThinMediumGap", "thinThickThinMediumGap",
         "thinThickLargeGap", "thickThinLargeGap",
         "thinThickThinLargeGap", "wave", "doubleWave", "dashSmallGap",
         "dashDotStroked", "threeDEmboss", "threeDEngrave", "outset",
         "inset")
# ECMA-376 의 조건부 서식 우선 (뒤가 앞을 덮는다)
COND = ("wholeTable", "band1Vert", "band2Vert", "band1Horz", "band2Horz",
        "firstCol", "lastCol", "firstRow", "lastRow",
        "nwCell", "neCell", "swCell", "seCell")
# 머리 서식을 켜는 조건부 종류 (조건 (나)의 네째 항)
HEAD_KINDS = ("firstRow", "firstCol")
_LAYER = {"스타일": 0, "스타일 조건부": 1, "표": 2, "칸": 3}


def kind_of(value) -> str:
    """`line` · `soft`(`none`·선언 없음 — 양보) · `nil`(지움)."""
    if value is None:
        return "soft"
    val = value["val"]
    if val == "nil":
        return "nil"
    if val in ("none", ""):
        return "soft"
    return "line"


def weight_of(value) -> Optional[int]:
    """가중치 = 굵기 × 선 번호. `dotted`·`dashed` 는 1. 모르면 `None`."""
    val = value["val"]
    if val in FLAT:
        return 1
    number = NUMBER.get(val)
    if number is None:
        return None
    try:
        size = int(value["sz"] or 0)
    except (TypeError, ValueError):
        size = 0
    return size * number


def dark_of(value):
    """색의 어두움 — `(R+B+2G, B+2G, G)`. 작은 쪽이 이긴다 (§3-4)."""
    color = (value.get("color") or "auto").strip().lower()
    if color in ("auto", ""):
        color = "000000"
    if len(color) != 6 or any(c not in "0123456789abcdef" for c in color):
        return None
    red, green, blue = (int(color[0:2], 16), int(color[2:4], 16),
                        int(color[4:6], 16))
    return (red + blue + 2 * green, blue + 2 * green, green)


def edges(props: ir0.Props, key: str) -> Dict[str, dict]:
    """`Prop` 에서 변별 선언. 값은 `{val, sz, color}`."""
    prop = props.get(key)
    out: Dict[str, dict] = {}
    if prop is None:
        return out
    for name, child in prop.children:
        if name in SIDES:
            out[name] = {"val": child.get("val", ""),
                         "sz": child.get("sz", ""),
                         "color": child.get("color", "")}
    return out


def sheet_of(doc: ir0.Document) -> Dict[str, dict]:
    """`styleId` → `{"whole": {...}, "cond": {종류: {...}}}`.

    **`basedOn` 사슬을 여기서 걷는다** — reader 는 선언만 담았다 (D-90).
    부모를 먼저 깔고 자식이 덮는다.
    """
    raw: Dict[str, dict] = {}
    based: Dict[str, str] = {}
    for one in doc.table_styles:
        got = {"whole": edges(one.props, "tblPr/tblBorders"), "cond": {}}
        for kind, props in one.cond:
            merged = {}
            merged.update(edges(props, "tblPr/tblBorders"))
            merged.update(edges(props, "tcPr/tcBorders"))
            if merged:
                got["cond"][kind] = merged
        raw[one.ident] = got
        if one.based:
            based[one.ident] = one.based

    out: Dict[str, dict] = {}
    for ident in sorted(raw):
        chain, cursor, seen = [], ident, set()
        while cursor and cursor in raw and cursor not in seen:
            seen.add(cursor)
            chain.append(cursor)
            cursor = based.get(cursor, "")
        whole: Dict[str, dict] = {}
        cond: Dict[str, dict] = {}
        for step in reversed(chain):
            whole.update(raw[step]["whole"])
            for kind, got in raw[step]["cond"].items():
                cond.setdefault(kind, {}).update(got)
        out[ident] = {"whole": whole, "cond": cond}
    return out


def look(table: ir0.Table) -> Dict[str, bool]:
    """`w:tblLook` — 어느 조건부를 켜 두었나. 속성과 비트마스크 둘 다."""
    prop = table.props.get("tblPr/tblLook")
    got = {"firstRow": False, "lastRow": False, "firstColumn": False,
           "lastColumn": False, "hBand": False, "vBand": False}
    if prop is None:
        return got
    named = {k: v for k, v in prop.attrs}
    if any(k in named for k in ("firstRow", "lastRow", "firstColumn",
                                "lastColumn", "noHBand", "noVBand")):
        got["firstRow"] = named.get("firstRow", "0") == "1"
        got["lastRow"] = named.get("lastRow", "0") == "1"
        got["firstColumn"] = named.get("firstColumn", "0") == "1"
        got["lastColumn"] = named.get("lastColumn", "0") == "1"
        got["hBand"] = named.get("noHBand", "0") != "1"
        got["vBand"] = named.get("noVBand", "0") != "1"
        return got
    try:
        bits = int(named.get("val", "0"), 16)
    except ValueError:
        return got
    got["firstRow"] = bool(bits & 0x0020)
    got["lastRow"] = bool(bits & 0x0040)
    got["firstColumn"] = bool(bits & 0x0080)
    got["lastColumn"] = bool(bits & 0x0100)
    got["hBand"] = not bits & 0x0200
    got["vBand"] = not bits & 0x0400
    return got


def _int(props: ir0.Props, key: str, default: int = 0) -> int:
    prop = props.get(key)
    if prop is None:
        return default
    try:
        return int(prop.get("w", "") or prop.get("val", "") or default)
    except (TypeError, ValueError):
        return default


def cell_spacing(table: ir0.Table) -> int:
    """`w:tblCellSpacing` — 0 이 아니면 충돌이 없다 (§2)."""
    return _int(table.props, "tblPr/tblCellSpacing")


def kinds_for(row, column, rows, width, flag):
    """그 칸에 걸리는 조건부 종류를 **우선 순서대로**."""
    out = ["wholeTable"]
    if flag["vBand"]:
        out.append("band1Vert" if column % 2 == 0 else "band2Vert")
    if flag["hBand"]:
        base = row - (1 if flag["firstRow"] else 0)
        out.append("band1Horz" if base % 2 == 0 else "band2Horz")
    if flag["firstColumn"] and column == 0:
        out.append("firstCol")
    if flag["lastColumn"] and column == width - 1:
        out.append("lastCol")
    if flag["firstRow"] and row == 0:
        out.append("firstRow")
    if flag["lastRow"] and row == rows - 1:
        out.append("lastRow")
    corner = {(0, 0): "nwCell", (0, width - 1): "neCell",
              (rows - 1, 0): "swCell", (rows - 1, width - 1): "seCell"}
    got = corner.get((row, column))
    if got:
        out.append(got)
    return [k for k in COND if k in out]


def cell_at(table: ir0.Table, origin):
    """원점 `(r, col)` 의 원문 칸. `gridBefore` 를 건너뛴다."""
    row, column = origin
    cursor = _int(table.rows[row].props, "trPr/gridBefore")
    for cell in table.rows[row].cells:
        wide = max(cell.grid_span, 1)
        if cursor <= column < cursor + wide:
            return cell
        cursor += wide
    return None


@dataclasses.dataclass(frozen=True)
class Report:
    """한 표의 테두리 판정. **집계만 낸다** — 구간 값은 쓰는 쪽이 없다."""

    lines: int = 0                   # 보이는 선 구간 수
    head_kind: str = ""              # 머리 서식을 켠 조건부 종류
    unknown: Tuple[str, ...] = ()    # 표에 없는 선 종류


class _Layer:
    """한 표의 층. `Report` 를 만드는 데만 쓴다."""

    def __init__(self, table: ir0.Table, sheet):
        self.table = table
        self.mark, self.origin, self.width, _note = _canon.build(table)
        self.rows = len(table.rows)
        self.spacing = cell_spacing(table)
        got = sheet.get(getattr(table.style, "ident", ""),
                        {"whole": {}, "cond": {}})
        self.whole = got["whole"]
        self.cond = got["cond"]
        self.flag = look(table)
        self.direct = edges(table.props, "tblPr/tblBorders")
        self.unknown = set()

    def _cell_decl(self, origin, side):
        if origin is None:
            return None
        cell = cell_at(self.table, origin)
        if cell is None:
            return None
        return edges(cell.props, "tcPr/tcBorders").get(side)

    def _cond_decl(self, origin, side):
        if origin is None or not self.cond:
            return None, ""
        got, name = None, ""
        for kind in kinds_for(origin[0], origin[1], self.rows,
                              self.width, self.flag):
            if kind == "wholeTable":
                continue
            here = self.cond.get(kind, {}).get(side)
            if here is not None:
                got, name = here, kind
        return got, name

    def _stack(self, origin, side):
        value, where, name = None, "", ""
        if self.whole.get(side) is not None:
            value, where = self.whole[side], "스타일"
        got, kind = self._cond_decl(origin, side)
        if got is not None:
            value, where, name = got, "스타일 조건부", kind
        if self.direct.get(side) is not None:
            value, where = self.direct[side], "표"
        got = self._cell_decl(origin, side)
        if got is not None:
            value, where = got, "칸"
        return value, where, name

    def _base(self, side, origin):
        value, where, name = None, "", ""
        if self.whole.get(side) is not None:
            value, where = self.whole[side], "스타일"
        got, kind = self._cond_decl(origin, side)
        if got is not None:
            value, where, name = got, "스타일 조건부", kind
        if self.direct.get(side) is not None:
            value, where = self.direct[side], "표"
        return value, where, name

    def _later(self, said):
        return max(said, key=lambda x: _LAYER.get(x[1], 0))

    def _resolve(self, one, two):
        """`borders.md` 의 충돌 해소 (D-60)."""
        left, right = kind_of(one[0]), kind_of(two[0])
        if self.spacing:                                    # §2
            for item, here in ((one, left), (two, right)):
                if here == "line":
                    return item
            return (None, "", "")
        if "nil" in (left, right):                          # §3-1
            said = [x for x, here in ((one, left), (two, right))
                    if here == "nil"]
            return (None, said[0][1], said[0][2])
        if left == "line" and right != "line":
            return one
        if right == "line" and left != "line":
            return two
        if left != "line" and right != "line":
            said = [x for x in (one, two) if x[0] is not None]
            return self._later(said) if said else (None, "", "")
        want = [weight_of(one[0]), weight_of(two[0])]       # §3-2
        for item, got in ((one, want[0]), (two, want[1])):
            if got is None:
                self.unknown.add(item[0]["val"])
        if want[0] is not None and want[1] is not None and want[0] != want[1]:
            return one if want[0] > want[1] else two
        rank = []                                           # §3-3
        for item in (one, two):
            val = item[0]["val"]
            rank.append(ORDER.index(val) if val in ORDER else len(ORDER))
        if rank[0] != rank[1]:
            return one if rank[0] < rank[1] else two
        dark = [dark_of(one[0]), dark_of(two[0])]           # §3-4
        if dark[0] is not None and dark[1] is not None and dark[0] != dark[1]:
            return one if dark[0] < dark[1] else two
        return self._later([one, two])                      # §3-5

    def _horz(self, row, column):
        up = self.origin[row - 1][column] if row > 0 else None
        down = self.origin[row][column] if row < self.rows else None
        if 0 < row < self.rows and up is not None and up == down:
            return INSIDE
        side = ("top" if row == 0
                else "bottom" if row == self.rows else "insideH")
        if up is None and down is None:
            return NONE
        one = self._stack(up, "bottom") if up is not None else (None, "", "")
        two = self._stack(down, "top") if down is not None else (None, "", "")
        value, _where, _name = self._resolve(one, two)
        if value is None and one[0] is None and two[0] is None:
            value, _where, _name = self._base(side, up or down)
        if value is None or value["val"] in BLANK:
            return NONE
        return LINE

    def _vert(self, row, column):
        left = self.origin[row][column - 1] if column > 0 else None
        right = (self.origin[row][column]
                 if column < self.width else None)
        if 0 < column < self.width and left is not None and left == right:
            return INSIDE
        side = ("left" if column == 0
                else "right" if column == self.width else "insideV")
        if left is None and right is None:
            return NONE
        one = (self._stack(left, "right") if left is not None
               else (None, "", ""))
        two = (self._stack(right, "left") if right is not None
               else (None, "", ""))
        value, _where, _name = self._resolve(one, two)
        if value is None and one[0] is None and two[0] is None:
            value, _where, _name = self._base(side, left or right)
        if value is None or value["val"] in BLANK:
            return NONE
        return LINE

    def report(self) -> Report:
        lines = 0
        for row in range(self.rows + 1):
            for column in range(self.width):
                if self._horz(row, column) == LINE:
                    lines += 1
        for row in range(self.rows):
            for column in range(self.width + 1):
                if self._vert(row, column) == LINE:
                    lines += 1
        head = ""
        for kind in HEAD_KINDS:
            if kind in self.cond and self.flag.get(kind, False):
                head = kind
                break
        return Report(lines=lines, head_kind=head,
                      unknown=tuple(sorted(self.unknown)))


def analyze(table: ir0.Table, sheet) -> Report:
    """표 하나의 테두리 판정. `sheet` 는 `sheet_of(doc)` 의 결과다."""
    return _Layer(table, sheet).report()
