# -*- coding: utf-8 -*-
"""T1b-0 — 격자의 **테두리 층**. 사실만 적고 판정하지 않는다. 측정 전용.

선은 칸의 네 변이 아니라 **격자선의 구간** 단위로 한 번만 적는다.

    가로 구간 H(r, c)   행 r-1 과 행 r 사이, 열 c 위.  r = 0 위 끝 · r = n 아래 끝
    세로 구간 V(r, c)   열 c-1 과 열 c 사이, 행 r 안.  c = 0 왼 끝 · c = m 오른 끝

구간 값은 셋이다.

    선          종류(single·double·thick·dashed …) · 굵기(sz) · 색
    없음        none · nil · 어느 층에도 지정 없음
    병합 안쪽   `gridSpan`·`vMerge` 로 덮인 영역의 **내부**. 구간 자체가 없다

## 합성 순서 (뒤가 앞을 덮는다)

    ① 표 스타일 전체       w:style/w:tblPr/w:tblBorders (basedOn 사슬)
    ② 표 스타일 조건부     w:tblStylePr — `w:tblLook` 이 켜 둔 종류만
    ③ 표의 직접 지정       w:tblBorders (insideH·insideV 포함)
    ④ 칸의 직접 지정       w:tcBorders

②의 종류 순서는 **ECMA-376** 이 정한 우선이다 (외부 표준 근거 — D-32 와
같은 지위다).

    wholeTable < band1Vert < band2Vert < band1Horz < band2Horz
               < firstCol < lastCol < firstRow < lastRow
               < nwCell < neCell < swCell < seCell

## 칸 사이 경계의 충돌 해소 — `02_docs/spec/borders.md`

근거는 **ISO/IEC 29500-1 §17.4.66** `tcBorders` 와 **MS-OI29500 2.1.169**
(Office 구현 노트)다. 규칙 전문은 `02_docs/spec/borders.md` 에 있고 여기서는
그것을 그대로 쓴다.

    §2  w:tblCellSpacing ≠ 0  →  충돌이 없다. 칸 테두리와 바깥 테두리를 모두
                                 표시한다
    §3-1 `none` 은 맞은편에 양보하고 `nil` 은 맞은편을 **지운다**
    §3-2 둘 다 선이면 가중치 = 굵기(1/8 pt) × 선 번호.
         `dotted`·`dashed` 는 가중치 1
    §3-3 가중치가 같으면 선 종류 순서
    §3-4 종류도 같으면 색이 어두운 쪽 (R+B+2G → B+2G → G)

`mode` 는 셋이다. **기본은 `spec`** 이고 나머지 둘은 T1b-0·T1b-1 이 "명세에
규칙이 없다" 고 보고했을 때 쓴 두 해석이다 — 수치를 견주려고 남겨 둔다.

    spec   위 규칙 (기본)
    or     한쪽이라도 선을 선언하면 선이 있다
    and    둘 다 선을 선언해야 선이 있다
"""
from __future__ import annotations

import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import canon as _canon                         # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
BLANK = ("none", "nil", "")
LINE, NONE, INSIDE = "선", "없음", "병합 안쪽"

# `spec` 규칙의 표. `02_docs/spec/borders.md` §3-2·§3-3 이 근거다.
# **번호 4~7 은 적지 않는다** — `dotted`·`dashed` 가 그 구간에 들어가지만 둘은
# 가중치가 1 로 고정이라 번호가 쓰이지 않고, 남는 두 자리를 추측으로 메우지
# 않는다. 표에 없는 종류는 `unknown` 으로 센다
FLAT = ("dotted", "dashed")                 # 가중치 1 (굵기와 무관)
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


def kind_of(value):
    """`선` · `soft`(`none`·선언 없음 — 양보) · `nil`(지움)."""
    if value is None:
        return "soft"
    val = value["val"]
    if val == "nil":
        return "nil"
    if val in ("none", ""):
        return "soft"
    return "line"


def weight_of(value):
    """가중치 = 굵기 × 선 번호. `dotted`·`dashed` 는 1. 모르는 종류는 `None`."""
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
    r, g, b = (int(color[0:2], 16), int(color[2:4], 16),
               int(color[4:6], 16))
    return (r + b + 2 * g, b + 2 * g, g)

# ECMA-376 의 조건부 서식 우선 (뒤가 앞을 덮는다)
COND = ("wholeTable", "band1Vert", "band2Vert", "band1Horz", "band2Horz",
        "firstCol", "lastCol", "firstRow", "lastRow",
        "nwCell", "neCell", "swCell", "seCell")
# 그림 표기
HGLYPH = {"double": "=", "dashed": "~", "dotted": "~", "dotDash": "~",
          "dotDotDash": "~", "wave": "~"}
VGLYPH = {"double": "‖", "dashed": ":", "dotted": ":", "dotDash": ":",
          "dotDotDash": ":", "wave": ":"}


def _edges_xml(node):
    out = {}
    if node is None:
        return out
    for side in SIDES:
        got = node.find(W + side)
        if got is not None:
            out[side] = {"val": got.get(W + "val", ""),
                         "sz": got.get(W + "sz", ""),
                         "color": got.get(W + "color", "")}
    return out


def edges_prop(props, key):
    """IR₀ 의 `Prop` 에서 변별 선언. 값은 `{val, sz, color}`."""
    prop = props.get(key)
    out = {}
    if prop is None:
        return out
    for name, child in prop.children:
        if name in SIDES:
            out[name] = {"val": child.get("val", ""),
                         "sz": child.get("sz", ""),
                         "color": child.get("color", "")}
    return out


def styles(src):
    """`styleId` → `{"whole": {...}, "cond": {종류: {...}}}`."""
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return {}
            root = ET.fromstring(zf.read("word/styles.xml"))
    except BaseException:                                   # noqa: BLE001
        return {}
    raw, based = {}, {}
    for style in root.findall(W + "style"):
        ident = style.get(W + "styleId", "")
        got = {"whole": _edges_xml(style.find(W + "tblPr/"
                                              + W + "tblBorders")),
               "cond": {}}
        for part in style.findall(W + "tblStylePr"):
            kind = part.get(W + "type", "")
            merged = {}
            merged.update(_edges_xml(part.find(W + "tblPr/" + W
                                               + "tblBorders")))
            merged.update(_edges_xml(part.find(W + "tcPr/" + W
                                               + "tcBorders")))
            if merged:
                got["cond"][kind] = merged
        raw[ident] = got
        parent = style.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val", "")
    out = {}
    for ident in sorted(raw):
        chain, cursor, seen = [], ident, set()
        while cursor and cursor in raw and cursor not in seen:
            seen.add(cursor)
            chain.append(cursor)
            cursor = based.get(cursor, "")
        whole, cond = {}, {}
        for step in reversed(chain):
            whole.update(raw[step]["whole"])
            for kind, got in raw[step]["cond"].items():
                cond.setdefault(kind, {}).update(got)
        out[ident] = {"whole": whole, "cond": cond}
    return out


def look(table):
    """`w:tblLook` — 어느 조건부를 켜 두었나. 속성과 비트마스크 둘 다 읽는다."""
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


def _int(props, key, default=0):
    prop = props.get(key)
    if prop is None:
        return default
    try:
        return int(prop.val or default)
    except (TypeError, ValueError):
        return default


def cell_spacing(table) -> int:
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


def tc_at(table, origin):
    """원점 `(r, col)` 의 **원문 `w:tc`** 와 그 행 안의 번호."""
    r, column = origin
    cursor = _int(table.rows[r].props, "trPr/gridBefore")
    for index, cell in enumerate(table.rows[r].cells):
        wide = max(cell.grid_span, 1)
        if cursor <= column < cursor + wide:
            return index, cell
        cursor += wide
    return -1, None


class Layer:
    """한 표의 테두리 층. `H[(r, c)]` · `V[(r, c)]` 에 `(값, 층, 상세)`."""

    def __init__(self, table, sheet, mode="spec"):
        self.table = table
        self.mode = mode
        self.mark, self.origin, self.width, self.note = _canon.build(table)
        self.rows = len(table.rows)
        self.spacing = cell_spacing(table)
        ident = table.style.ident
        got = sheet.get(ident, {"whole": {}, "cond": {}})
        self.whole = got["whole"]
        self.cond = got["cond"]
        self.flag = look(table)
        self.direct = edges_prop(table.props, "tblPr/tblBorders")
        self.used = set()            # 실제로 값을 정한 조건부 종류
        self.clash = 0               # 선 대 없음 (T1b-0 과 같은 셈)
        self.clash_nil = 0           # 그중 없음 쪽이 `nil` — 선이 지워진다
        self.clash_none = 0          # 그중 없음 쪽이 `none` — 선이 남는다
        self.unknown = set()         # 표에 없는 선 종류
        self.H, self.V = {}, {}
        self._build()

    # ── 층별 값 ──────────────────────────────────────────────────────
    def _cell_decl(self, origin, side):
        """④ 칸의 직접 지정."""
        if origin is None:
            return None
        _index, cell = tc_at(self.table, origin)
        if cell is None:
            return None
        return edges_prop(cell.props, "tcPr/tcBorders").get(side)

    def _cond_decl(self, origin, side):
        """② 조건부. `(값, 종류)` 또는 `(None, "")`."""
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
        """①②③④ 를 겹친 `(값, 층, 조건부 종류)`."""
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

    _LAYER = {"스타일": 0, "스타일 조건부": 1, "표": 2, "칸": 3}

    def _later(self, said):
        """뜻이 같을 때 **뒤의 층**(칸 쪽)을 쓴다 (§3-5)."""
        return max(said, key=lambda x: self._LAYER.get(x[1], 0))

    def _spec(self, one, two):
        """`02_docs/spec/borders.md` 의 충돌 해소."""
        a, b = kind_of(one[0]), kind_of(two[0])
        # §2 — 칸 사이가 떨어져 있으면 충돌이 없다. 둘 다 표시한다
        if self.spacing:
            for item, here in ((one, a), (two, b)):
                if here == "line":
                    return item
            return (None, "", "")
        # 선 대 없음을 **T1b-0 과 같은 셈으로** 센다 (수치 대조용)
        if ("line" in (a, b)) and ({a, b} & {"soft", "nil"}):
            if one[0] is not None and two[0] is not None:
                self.clash += 1
                if "nil" in (a, b):
                    self.clash_nil += 1
                else:
                    self.clash_none += 1
        # §3-1 — `nil` 이 맞은편을 지운다
        if "nil" in (a, b):
            said = [x for x, here in ((one, a), (two, b)) if here == "nil"]
            return (None, said[0][1], said[0][2])
        # §3-1 — `none`·선언 없음은 맞은편에 양보한다
        if a == "line" and b != "line":
            return one
        if b == "line" and a != "line":
            return two
        if a != "line" and b != "line":
            said = [x for x in (one, two) if x[0] is not None]
            return self._later(said) if said else (None, "", "")
        # §3-2 — 가중치
        want = [weight_of(one[0]), weight_of(two[0])]
        for item, got in ((one, want[0]), (two, want[1])):
            if got is None:
                self.unknown.add(item[0]["val"])
        if want[0] is not None and want[1] is not None and want[0] != want[1]:
            return one if want[0] > want[1] else two
        # §3-3 — 선 종류 순서
        rank = []
        for item in (one, two):
            val = item[0]["val"]
            rank.append(ORDER.index(val) if val in ORDER else len(ORDER))
        if rank[0] != rank[1]:
            return one if rank[0] < rank[1] else two
        # §3-4 — 색이 어두운 쪽
        dark = [dark_of(one[0]), dark_of(two[0])]
        if dark[0] is not None and dark[1] is not None and dark[0] != dark[1]:
            return one if dark[0] < dark[1] else two
        # §3-5
        return self._later([one, two])

    def _resolve(self, one, two):
        """두 쪽의 `(값, 층, 종류)` 에서 최종. `mode` 가 규칙을 고른다."""
        if self.mode == "spec":
            return self._spec(one, two)
        said = [x for x in (one, two) if x[0] is not None]
        if not said:
            return None, "", ""
        if len(said) == 1:
            return said[0]
        a, b = said
        shown = [a[0]["val"] not in BLANK, b[0]["val"] not in BLANK]
        if shown[0] != shown[1]:
            self.clash += 1
            want = any(shown) if self.mode == "or" else all(shown)
            for item, got in zip(said, shown):
                if got == want:
                    return item
        return self._later(said)

    # ── 구간 ─────────────────────────────────────────────────────────
    def _build(self):
        for r in range(self.rows + 1):
            for c in range(self.width):
                self.H[(r, c)] = self._horz(r, c)
        for r in range(self.rows):
            for c in range(self.width + 1):
                self.V[(r, c)] = self._vert(r, c)

    def _horz(self, r, c):
        up = self.origin[r - 1][c] if r > 0 else None
        down = self.origin[r][c] if r < self.rows else None
        if 0 < r < self.rows and up is not None and up == down:
            return (INSIDE, "", "")
        side = "top" if r == 0 else "bottom" if r == self.rows else "insideH"
        if up is None and down is None:
            return (NONE, "", "")
        # 맞댄 칸의 **자기 변**을 읽는다 — 위 칸은 `bottom`, 아래 칸은 `top`.
        # 표의 끝에서는 한쪽만 있으므로 그 한쪽이 그대로 최종이다
        one = self._stack(up, "bottom") if up is not None else (None, "", "")
        two = self._stack(down, "top") if down is not None else (None, "", "")
        value, where, name = self._resolve(one, two)
        if value is None and one[0] is None and two[0] is None:
            value, where, name = self._base(side, up or down)
        if value is None or value["val"] in BLANK:
            return (NONE, where, name)
        return (LINE, where, name, value)

    def _vert(self, r, c):
        left = self.origin[r][c - 1] if c > 0 else None
        right = self.origin[r][c] if c < self.width else None
        if 0 < c < self.width and left is not None and left == right:
            return (INSIDE, "", "")
        side = "left" if c == 0 else "right" if c == self.width else "insideV"
        one = self._stack(left, "right") if left else (None, "", "")
        two = self._stack(right, "left") if right else (None, "", "")
        if left is None and right is None:
            return (NONE, "", "")
        value, where, name = self._resolve(one, two)
        if value is None and one[0] is None and two[0] is None:
            value, where, name = self._base(side, left or right)
        if value is None or value["val"] in BLANK:
            return (NONE, where, name)
        return (LINE, where, name, value)

    def _base(self, side, origin):
        """칸이 그 변을 말하지 않으면 **격자선의 밑값**을 쓴다."""
        value, where, name = None, "", ""
        if self.whole.get(side) is not None:
            value, where = self.whole[side], "스타일"
        got, kind = self._cond_decl(origin, side)
        if got is not None:
            value, where, name = got, "스타일 조건부", kind
        if self.direct.get(side) is not None:
            value, where = self.direct[side], "표"
        if where == "스타일 조건부":
            self.used.add(name)
        return value, where, name

    # ── 그림 ─────────────────────────────────────────────────────────
    def picture(self, cells=None):
        """`+---+===+` 꼴 그림. `cells` 를 주면 칸 기호를 그것으로 쓴다."""
        glyph = cells if cells is not None else [
            "".join(line) for line in self.mark]
        out = []
        for r in range(self.rows + 1):
            line = []
            for c in range(self.width):
                got = self.H[(r, c)]
                mark = "-" if got[0] == LINE else " "
                if got[0] == LINE:
                    mark = HGLYPH.get(got[3]["val"], "-")
                line.append("+" + mark * 3)
            out.append("".join(line) + "+")
            if r == self.rows:
                break
            body = []
            for c in range(self.width + 1):
                got = self.V[(r, c)]
                bar = " "
                if got[0] == LINE:
                    bar = VGLYPH.get(got[3]["val"], "|")
                body.append(bar)
                if c < self.width:
                    body.append(" %s " % glyph[r][c])
            out.append("".join(body))
        return out

    # ── 대응표 ───────────────────────────────────────────────────────
    def mapping(self):
        """칸마다 `(r, k번째 w:tc) → 격자 열 c₁~c₂ · 덮는 행 r₁~r₂` 와 검사."""
        got, bad = [], []
        owner = {}
        for r in range(self.rows):
            cursor = _int(self.table.rows[r].props, "trPr/gridBefore")
            for index, cell in enumerate(self.table.rows[r].cells):
                wide = max(cell.grid_span, 1)
                lo, hi = cursor, min(cursor + wide, self.width) - 1
                # **이어가는 칸은 소유자가 아니다.** `vMerge=continue` 와
                # `hMerge=continue` 는 자기 `w:tc` 를 갖지만 격자에서는
                # `↑`·`←` 로 다른 원점을 가리킨다. 소유자로 세면 그 칸이
                # `w:tc` 둘에 속한 것으로 보인다 (실측 `sample body[1] r1c0`)
                if (cell.v_merge == "continue"
                        or _canon._h_merge(cell) == "continue"):
                    cursor += wide
                    continue
                if hi < lo:
                    bad.append("r%d 의 %d번째 w:tc 가 격자 밖이다" % (r, index))
                    cursor += wide
                    continue
                rows = [r]
                for down in range(r + 1, self.rows):
                    if self.origin[down][lo] == (r, lo):
                        rows.append(down)
                    else:
                        break
                got.append({"row": r, "tc": index, "c1": lo, "c2": hi,
                            "r1": rows[0], "r2": rows[-1]})
                for rr in rows:
                    for cc in range(lo, hi + 1):
                        key = (rr, cc)
                        if key in owner:
                            bad.append("r%dc%d 가 w:tc 둘에 속한다 (%s · %s)"
                                       % (rr, cc, owner[key], (r, index)))
                        owner[key] = (r, index)
                cursor += wide
        for r in range(self.rows):
            for c in range(self.width):
                if self.mark[r][c] == _canon.OUT:
                    if (r, c) in owner:
                        bad.append("r%dc%d 가 `·` 인데 w:tc 가 있다" % (r, c))
                elif (r, c) not in owner:
                    bad.append("r%dc%d 에 w:tc 가 없다" % (r, c))
        return got, bad

    # ── 여백 ─────────────────────────────────────────────────────────
    def margins(self):
        """표 기본 여백과 **다른** 칸의 수. 기록만 하고 판정에 쓰지 않는다."""
        base = {}
        prop = self.table.props.get("tblPr/tblCellMar")
        if prop is not None:
            for name, child in prop.children:
                base[name] = child.get("w", "")
        odd = 0
        for row in self.table.rows:
            for cell in row.cells:
                here = {}
                got = cell.props.get("tcPr/tcMar")
                if got is not None:
                    for name, child in got.children:
                        here[name] = child.get("w", "")
                if here and any(base.get(k) != v for k, v in here.items()):
                    odd += 1
        return base, odd
