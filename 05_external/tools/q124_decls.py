# -*- coding: utf-8 -*-
"""Q-124 — 높이 추정기가 읽지 않는 선언을 원문에서 읽는다 (F-97 · 측정 전용).

제품 · 검사기 · 정답지를 바꾸지 않는다. 제품은 `--src` 로 받은 **사본**
(`git archive <커밋> 03_src`)에서 import 한다 — 작업 트리의 `03_src` 를 읽지
않는다. 결과에는 사본의 자리가 아니라 `--tree`(묶음 해시)를 적는다.

    python3 -B q124_decls.py --src <사본/03_src> --tree <묶음 해시> <경로 목록>

경로 목록은 저장소 뿌리에서 본 **상대 경로**를 한 줄에 하나씩 적은 파일이다
(공백이 든 파일 이름이 있어 쉘 인자로 넘기지 않는다). 표준 출력에 선언
분포 표를 낸다. `q124_ablate.py` 가 이 모듈을 import 해 변형을 만든다.

## 왜 원문을 읽나

스타일 사슬 · `docDefaults` · 번호 정의 · `docGrid` 는 IR₀ 에 없다 — IR₀ 의
`StyleRef` 는 글자 크기 · 굵게 · 앞 간격(`before` 하나) · 번호 · 쪽 나눔만
싣고, `pPr` 이 없는 문단(`ident` 가 빈 값)에는 기본 문단 스타일을 붙이지
않는다. 그래서 `word/styles.xml` · `word/numbering.xml` · `word/document.xml`
을 `zipfile` + `xml.etree` 로 직접 읽고 IR₀ 와 이렇게 맞댄다.

    문단      `style.ident` 의 스타일. 빈 값이거나 styles.xml 에 없으면
              기본 문단 스타일(`w:type="paragraph" w:default="1"`)
    표 안     가장 안쪽 표의 `style.ident`. 빈 값이거나 없으면 기본 표 스타일
    절        `w:sectPr` 을 `parse._sections` 와 같은 순서로 모은다 —
              `w:body` 직속을 차례로 보며 `w:p`·`w:tbl`·`w:sdt` 안의 것, 그다음
              직속 것. 수가 `doc.sections` 와 다르면 그 문서의 격자는 읽지
              않는다(어긋남으로 센다)

## 우선순위 — 가까운 선언이 이긴다

    문단 직접 > 문단 스타일 사슬(basedOn) > 표 스타일 사슬(표 안 문단) > docDefaults
    (표 안 문단의 스타일이 기본 문단 스타일이면 `W` 는 표 스타일을 앞에 둔다)

**속성마다 따로 물려받는다** — `w:spacing` 의 `before` 와 `line` 은 다른 층에서
올 수 있다. `line` 과 `lineRule` 은 한 짝이다: `line` 을 선언한 층의
`lineRule`(없으면 `auto`)을 쓴다. 들여쓰기는 `left`(없으면 같은 층의 `start`)
와 `right`(없으면 `end`)를 따로 물려받는다. 사슬은 16 칸에서 끊고(순환 방어),
가리키는 스타일이 없으면 거기서 멈춘다.

## 정의가 갈리는 자리 — 두 값을 낸다

- **표 안 문단에서 표 스타일과 기본 문단 스타일의 순서.** `W` = 문단의 스타일이
  기본 문단 스타일(`pStyle` 없음 포함)이면 표 스타일 사슬이 그보다 앞이다(Word 가
  표 글자에서 보이는 순서) · `E` = 언제나 문단 스타일 사슬이 앞이다(ECMA-376
  Part 1 §17.7.2 의 층 순서). 표 밖 문단과 다른 스타일의 문단은 둘이 같다.
  줄 간격 · 앞뒤 간격은 두 값을 다 내고(`line` · `line_e` 꼴), 격자 · 들여쓰기
  · 세기만 하는 것은 `W` 로 읽는다.
- **번호 정의의 들여쓰기**(`w:lvl/w:pPr/w:ind`)가 문단 스타일과 겹칠 때.
  `A` = 번호 > 문단 스타일(Word 가 문단에 직접 건 번호에서 보이는 순서) ·
  `B` = 문단 스타일 > 번호(ECMA-376 Part 1 §17.7.2 의 층 순서). 문단 직접은
  둘 다 맨 앞이다. 번호는 문단 직접 `numPr` 가 이기고, 없으면 스타일 사슬의
  `numPr` 이다. `numId` 가 `0` 이면 번호가 없다. `w:num` 의 `lvlOverride/w:lvl`
  이 있으면 그것이, 없으면 `abstractNum` 의 `w:lvl` 이다(`numStyleLink` 는 한
  번 따라간다).
- **칸 여백**: 칸 `tcMar` > 표 직접 `tblCellMar` > 표 스타일 사슬의
  `tblCellMar`(표에 스타일이 없으면 기본 표 스타일의 사슬). 쪽마다 따로
  물려받는다. `w:type` 이 `dxa`(또는 없음)이면 `w:w` twip · `nil` 이면 0 ·
  그 밖(`pct` · `auto`)은 0 으로 두고 센다.

## 세기만 하는 것 (변형에 쓰지 않는다)

`contextualSpacing` 이 켜진 문단 · `beforeLines`/`afterLines` ·
`beforeAutospacing`/`afterAutospacing` · 글자 단위 들여쓰기(`leftChars` 등) ·
`firstLine`/`hanging` · `docGrid` 의 글자 격자(`charSpace`).

## 한 방향만 세는 칸

없다 — 분포는 출처마다 그 선언이 **있는** 문단과 문서를 센다. 출처가 없는
문단은 `없음` 칸에 센다.
"""

import sys

from q111_common import take_src

if __name__ == "__main__":
    SRC, TREE, ARGV = take_src(sys.argv)

import collections  # noqa: E402
import unicodedata  # noqa: E402
import xml.etree.ElementTree as ET  # noqa: E402
import zipfile  # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

# on/off 의 "끔" — ECMA-376 §17.17.4 `ST_OnOff`. 글자로 적는다
OFF = ("0", "false", "off")
MAX_CHAIN = 16

# 읽는 `w:spacing` 속성. 앞 넷은 변형이 쓰고 뒤 넷은 세기만 한다
SPACING = ("before", "after", "line", "lineRule", "beforeLines",
           "afterLines", "beforeAutospacing", "afterAutospacing")
IND = ("left", "start", "right", "end", "hanging", "firstLine", "leftChars",
       "startChars", "rightChars", "endChars", "hangingChars",
       "firstLineChars")
SIDES = ("top", "bottom", "left", "right")
# 쪽 이름의 다른 꼴(`start` · `end`). 같은 층에 둘 다 있으면 앞 이름이 이긴다
SIDE_ALIAS = {"left": ("left", "start"), "right": ("right", "end"),
              "top": ("top",), "bottom": ("bottom",)}
# 줄 격자를 거는 `w:docGrid@w:type`
LINE_GRIDS = ("lines", "linesAndChars")

SOURCE_NAMES = {"direct": "직접", "style": "스타일", "table": "표 스타일",
                "numbering": "번호", "defaults": "docDefaults",
                None: "없음"}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def to_int(text):
    """정수로. 못 읽으면 `None` — 그 층은 선언하지 않은 것으로 본다."""
    try:
        return int(text)
    except (TypeError, ValueError):
        return None


def on(val):
    """on/off 원소의 값. `w:val` 이 없으면 켬이다."""
    return (val or "") not in OFF


# ── 한 층 — 문단 속성 묶음 하나 ─────────────────────────────────────────


class Layer(object):
    """`w:pPr` 하나에서 읽은 것 — 줄 간격 · 앞뒤 간격 · 들여쓰기 · 격자."""

    __slots__ = ("spacing", "ind", "snap", "ctx")

    def __init__(self, spacing=None, ind=None, snap=None, ctx=None):
        self.spacing = spacing or {}     # 속성 이름 → 원문 값
        self.ind = ind or {}
        self.snap = snap                 # None = 선언 없음
        self.ctx = ctx


def layer_from_xml(ppr):
    """`w:pPr` 원소 → `Layer`. 원소가 없으면 빈 층."""
    if ppr is None:
        return Layer()
    spacing = {}
    node = ppr.find(W + "spacing")
    if node is not None:
        for key, value in node.attrib.items():
            if local(key) in SPACING:
                spacing[local(key)] = value
    ind = {}
    node = ppr.find(W + "ind")
    if node is not None:
        for key, value in node.attrib.items():
            if local(key) in IND:
                ind[local(key)] = value
    snap = ppr.find(W + "snapToGrid")
    ctx = ppr.find(W + "contextualSpacing")
    return Layer(spacing, ind,
                 None if snap is None else on(snap.get(W + "val")),
                 None if ctx is None else on(ctx.get(W + "val")))


def layer_from_props(props):
    """IR₀ 문단의 `props`(`pPr/spacing` 꼴 키) → `Layer`. 제품이 읽는 층이다."""
    spacing = {}
    got = props.get("pPr/spacing")
    if got is not None:
        spacing = {k: v for k, v in got.attrs if k in SPACING}
    ind = {}
    got = props.get("pPr/ind")
    if got is not None:
        ind = {k: v for k, v in got.attrs if k in IND}
    snap = props.get("pPr/snapToGrid")
    ctx = props.get("pPr/contextualSpacing")
    return Layer(spacing, ind,
                 None if snap is None else on(snap.get("val") or None),
                 None if ctx is None else on(ctx.get("val") or None))


def margins_from_xml(node):
    """`w:tblCellMar` · `w:tcMar` 원소 → `{쪽: (twip, 종류)}`."""
    out = {}
    if node is None:
        return out
    for side, names in SIDE_ALIAS.items():
        for name in names:
            child = node.find(W + name)
            if child is None:
                continue
            out[side] = margin_value(child.get(W + "w"), child.get(W + "type"))
            break
    return out


def margins_from_prop(prop):
    """IR₀ `Prop`(`tcPr/tcMar` · `tblPr/tblCellMar`) → `{쪽: (twip, 종류)}`."""
    out = {}
    if prop is None:
        return out
    for side, names in SIDE_ALIAS.items():
        for name in names:
            child = prop.child(name)
            if child is None:
                continue
            out[side] = margin_value(child.get("w") or None,
                                     child.get("type") or None)
            break
    return out


def margin_value(width, kind):
    """`(twip, 종류)`. `dxa`·없음 → `w` · `nil` → 0 · 그 밖은 0 (종류를 남긴다)."""
    kind = kind or "dxa"
    if kind == "dxa":
        return (max(to_int(width) or 0, 0), kind)
    return (0, kind)


# ── 문서 하나의 선언 ────────────────────────────────────────────────────


class Style(object):
    __slots__ = ("ident", "kind", "based", "default", "layer", "num",
                 "margins")

    def __init__(self, ident, kind, based, default, layer, num, margins):
        self.ident = ident
        self.kind = kind
        self.based = based
        self.default = default
        self.layer = layer
        self.num = num               # (numId, ilvl) 또는 None
        self.margins = margins       # 표 스타일의 `tblCellMar`


class Decls(object):
    """한 문서의 `styles.xml` · `numbering.xml` · `document.xml`(절) 선언."""

    def __init__(self, zf, sections):
        self.styles = {}
        self.defaults = Layer()
        self.default_para = None
        self.default_table = None
        self.missing = collections.Counter()   # 사슬이 끊긴 자리 (센다)
        self._read_styles(_read(zf, "word/styles.xml"))
        self.abstract = {}       # abstractNumId → {ilvl: Layer}
        self.links = {}          # abstractNumId → numStyleLink styleId
        self.nums = {}           # numId → (abstractNumId, {ilvl: Layer})
        self._read_numbering(_read(zf, "word/numbering.xml"))
        self.grids = read_grids(_read(zf, "word/document.xml"))
        self.grid_aligned = len(self.grids) == len(sections)
        self._chain_cache = {}

    # ── styles.xml ──
    def _read_styles(self, data):
        root = _xml(data)
        if root is None:
            return
        ppr = root.find(W + "docDefaults/" + W + "pPrDefault/" + W + "pPr")
        self.defaults = layer_from_xml(ppr)
        for node in root.findall(W + "style"):
            ident = node.get(W + "styleId") or ""
            kind = node.get(W + "type") or "paragraph"
            based = node.find(W + "basedOn")
            num = node.find(W + "pPr/" + W + "numPr")
            pair = None
            if num is not None:
                one = num.find(W + "numId")
                two = num.find(W + "ilvl")
                if one is not None:
                    pair = (one.get(W + "val") or "",
                            to_int(two.get(W + "val")) if two is not None
                            else None)
            style = Style(
                ident=ident, kind=kind,
                based=based.get(W + "val", "") if based is not None else "",
                default=on(node.get(W + "default")) if node.get(
                    W + "default") is not None else False,
                layer=layer_from_xml(node.find(W + "pPr")),
                num=pair,
                margins=margins_from_xml(node.find(
                    W + "tblPr/" + W + "tblCellMar")))
            # 같은 styleId 가 둘이면 **먼저 나온 것**을 쓴다 (문서 순서)
            self.styles.setdefault(ident, style)
            if style.default and kind == "paragraph" and \
                    self.default_para is None:
                self.default_para = ident
            if style.default and kind == "table" and \
                    self.default_table is None:
                self.default_table = ident

    def chain(self, ident, kind):
        """스타일 사슬 — 가까운 것부터. 없거나 순환이면 거기서 멈춘다."""
        key = (ident, kind)
        if key in self._chain_cache:
            return self._chain_cache[key]
        out = []
        seen = set()
        cur = ident
        for _ in range(MAX_CHAIN):
            if not cur or cur in seen:
                break
            style = self.styles.get(cur)
            if style is None:
                self.missing[kind] += 1
                break
            seen.add(cur)
            out.append(style)
            cur = style.based
        self._chain_cache[key] = out
        return out

    def para_chain(self, para):
        """문단 스타일 사슬. 빈 `ident` 나 없는 스타일이면 기본 문단 스타일."""
        ident = para.style.ident
        if not ident or ident not in self.styles:
            ident = self.default_para or ""
        return self.chain(ident, "paragraph")

    def table_chain(self, table):
        """표 스타일 사슬. 빈 `ident` 나 없는 스타일이면 기본 표 스타일."""
        if table is None:
            return []
        ident = table.style.ident
        if not ident or ident not in self.styles:
            ident = self.default_table or ""
        return self.chain(ident, "table")

    # ── numbering.xml ──
    def _read_numbering(self, data):
        root = _xml(data)
        if root is None:
            return
        for node in root.findall(W + "abstractNum"):
            ident = node.get(W + "abstractNumId") or ""
            levels = {}
            for lvl in node.findall(W + "lvl"):
                index = to_int(lvl.get(W + "ilvl"))
                if index is not None:
                    levels[index] = layer_from_xml(lvl.find(W + "pPr"))
            self.abstract[ident] = levels
            link = node.find(W + "numStyleLink")
            if link is not None:
                self.links[ident] = link.get(W + "val") or ""
        for node in root.findall(W + "num"):
            ident = node.get(W + "numId") or ""
            abstract = node.find(W + "abstractNumId")
            over = {}
            for item in node.findall(W + "lvlOverride"):
                index = to_int(item.get(W + "ilvl"))
                lvl = item.find(W + "lvl")
                if index is not None and lvl is not None:
                    over[index] = layer_from_xml(lvl.find(W + "pPr"))
            self.nums[ident] = (abstract.get(W + "val") or ""
                               if abstract is not None else "", over)

    def numbering_of(self, para):
        """문단의 실효 `(numId, ilvl)`. 문단 직접이 이기고 없으면 스타일 사슬."""
        ref = para.numbering
        if ref is not None and ref.num_id:
            return (ref.num_id, ref.level)
        for style in self.para_chain(para):
            if style.num is not None and style.num[0]:
                return (style.num[0], style.num[1] or 0)
        return None

    def level_layer(self, num_id, ilvl, depth=0):
        """번호 수준의 `w:pPr`. `lvlOverride/w:lvl` → `abstractNum` 순."""
        if num_id in ("", "0") or num_id not in self.nums or depth > 2:
            return None
        abstract, over = self.nums[num_id]
        if ilvl in over:
            return over[ilvl]
        levels = self.abstract.get(abstract, {})
        if ilvl in levels:
            return levels[ilvl]
        link = self.links.get(abstract)
        if link:
            for style in self.chain(link, "numbering"):
                if style.num is not None and style.num[0]:
                    return self.level_layer(style.num[0], ilvl, depth + 1)
        return None

    # ── 문단 하나 ──
    def para_decl(self, para, table):
        """문단 하나의 실효 선언 — 출처와 함께."""
        direct = layer_from_props(para.props)
        chain = self.para_chain(para)
        styles = [("style", s.layer) for s in chain]
        tables = [("table", s.layer) for s in self.table_chain(table)]
        numbered = self.numbering_of(para)
        level = (self.level_layer(numbered[0], numbered[1])
                 if numbered is not None else None)
        # 표 안 문단의 스타일이 **기본 문단 스타일**이면 Word 는 표 스타일을
        # 그보다 앞에 둔다(W). ECMA-376 §17.7.2 의 층 순서는 언제나 문단 스타일이
        # 앞이다(E). 표 밖이거나 다른 스타일이면 둘이 같다
        plain = bool(chain) and chain[0].ident == self.default_para
        middle_w = tables + styles if (table is not None and plain) \
            else styles + tables
        middle_e = styles + tables
        dflt = [("defaults", self.defaults)]
        base = [("direct", direct)] + middle_w + dflt
        ecma = [("direct", direct)] + middle_e + dflt
        out = ParaDecl()
        out.line = _pick_line(base)
        out.before = _pick_spacing(base, "before")
        out.after = _pick_spacing(base, "after")
        out.line_e = _pick_line(ecma)
        out.before_e = _pick_spacing(ecma, "before")
        out.after_e = _pick_spacing(ecma, "after")
        for name in ("beforeLines", "afterLines", "beforeAutospacing",
                     "afterAutospacing"):
            got = _pick_raw(base, name)
            if got is not None:
                out.extra.append((name, got))
        out.snap = _pick_flag(base, "snap", True)
        out.ctx = _pick_flag(base, "ctx", False)
        numl = [("numbering", level)] if level is not None else []
        order_a = [("direct", direct)] + numl + middle_w + dflt
        order_b = [("direct", direct)] + middle_w + numl + dflt
        out.ind_a = _pick_ind(order_a)
        out.ind_b = _pick_ind(order_b)
        for name in ("hanging", "firstLine", "leftChars", "startChars",
                     "rightChars", "endChars", "hangingChars",
                     "firstLineChars"):
            got = _pick_raw_ind(order_a, name)
            if got is not None:
                out.extra.append((name, got))
        out.numbered = numbered is not None and numbered[0] not in ("", "0")
        return out

    # ── 표 ──
    def table_margins(self, table):
        """표 하나의 칸 여백 기본값 — `{쪽: (twip, 출처, 종류)}`."""
        direct = margins_from_prop(table.props.get("tblPr/tblCellMar"))
        # 표가 스스로 건 스타일이 styles.xml 에 있으면 `style`, 아니면 기본 표
        # 스타일의 사슬이라 `table_default` 로 센다
        own = bool(table.style.ident) and table.style.ident in self.styles
        out = {}
        for side in SIDES:
            if side in direct:
                out[side] = (direct[side][0], "direct", direct[side][1])
                continue
            for style in self.table_chain(table):
                if side in style.margins:
                    got = style.margins[side]
                    out[side] = (got[0], "style" if own else "table_default",
                                 got[1])
                    break
        return out


class ParaDecl(object):
    """문단 하나의 실효 선언. 값마다 `(값, 출처)` 꼴이다."""

    __slots__ = ("line", "before", "after", "line_e", "before_e", "after_e",
                 "snap", "ctx", "ind_a", "ind_b", "extra", "numbered")

    def __init__(self):
        self.line = (None, "auto", None)     # (line, lineRule, 출처) — W 순서
        self.before = (None, None)
        self.after = (None, None)
        self.line_e = (None, "auto", None)   # E 순서 (ECMA 층 순서)
        self.before_e = (None, None)
        self.after_e = (None, None)
        self.snap = (True, None)
        self.ctx = (False, None)
        self.ind_a = ((None, None), (None, None))   # ((left, 출처), (right, 출처))
        self.ind_b = ((None, None), (None, None))
        self.extra = []
        self.numbered = False


def _pick_line(layers):
    for source, layer in layers:
        if "line" in layer.spacing:
            value = to_int(layer.spacing["line"])
            if value is None:
                continue
            return (value, layer.spacing.get("lineRule") or "auto", source)
    return (None, "auto", None)


def _pick_spacing(layers, name):
    for source, layer in layers:
        if name in layer.spacing:
            value = to_int(layer.spacing[name])
            if value is None:
                continue
            return (value, source)
    return (None, None)


def _pick_raw(layers, name):
    for source, layer in layers:
        if name in layer.spacing:
            return source
    return None


def _pick_raw_ind(layers, name):
    for source, layer in layers:
        if name in layer.ind:
            return source
    return None


def _pick_flag(layers, attr, fallback):
    for source, layer in layers:
        got = getattr(layer, attr)
        if got is not None:
            return (got, source)
    return (fallback, None)


def _pick_ind(layers):
    out = []
    for side in ("left", "right"):
        found = (None, None)
        for source, layer in layers:
            value = None
            for name in SIDE_ALIAS[side]:
                if name in layer.ind:
                    value = to_int(layer.ind[name])
                    if value is not None:
                        break
            if value is not None:
                found = (value, source)
                break
        out.append(found)
    return tuple(out)


def read_grids(data):
    """`w:sectPr` 마다 `(type, linePitch)` — `parse._sections` 와 같은 순서."""
    root = _xml(data)
    out = []
    if root is None:
        return out
    body = root.find(W + "body")
    if body is None:
        return out
    for child in body:
        if child.tag in (W + "p", W + "tbl", W + "sdt"):
            for node in child.iter(W + "sectPr"):
                out.append(_grid(node))
        elif child.tag == W + "sectPr":
            out.append(_grid(child))
    return out


def _grid(sect):
    node = sect.find(W + "docGrid")
    if node is None:
        return ("", 0, None)
    return (node.get(W + "type") or "", to_int(node.get(W + "linePitch")) or 0,
            node.get(W + "charSpace"))


def _read(zf, name):
    try:
        return zf.read(name)
    except KeyError:
        return None


def _xml(data):
    if not data:
        return None
    try:
        return ET.fromstring(data)
    except ET.ParseError:
        return None


# ── IR₀ 걷기 ────────────────────────────────────────────────────────────


def walk(blocks, ir0, table=None):
    """`(문단, 가장 안쪽 표)` — `heights.block_height` 가 보는 문단 전부.

    표 칸과 블록 `Sdt` 안까지 내려간다. 인라인 `Sdt` 안 문단은 따로 높이를
    갖지 않으므로(그 글자는 바깥 문단의 줄에 든다) 내지 않는다.
    """
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            yield block, table
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for cell in row.cells:
                    for item in walk(cell.blocks, ir0, block):
                        yield item
        elif isinstance(block, ir0.Sdt):
            for item in walk(block.blocks, ir0, table):
                yield item


def tables_of(blocks, ir0):
    """표 전부 — 중첩 표를 포함해 문서 순서로."""
    for block in blocks:
        if isinstance(block, ir0.Table):
            yield block
            for row in block.rows:
                for cell in row.cells:
                    for inner in tables_of(cell.blocks, ir0):
                        yield inner
        elif isinstance(block, ir0.Sdt):
            for inner in tables_of(block.blocks, ir0):
                yield inner


def hangul_ratio(doc, ir0):
    """본문 글자(공백 아닌 것) 가운데 한글 음절(U+AC00–U+D7A3)의 비율."""
    total = hangul = 0
    for para, _ in walk(doc.body, ir0):
        for ch in para.text:
            if ch.isspace():
                continue
            total += 1
            if "가" <= ch <= "힣":
                hangul += 1
    return (hangul / float(total)) if total else 0.0, total


def is_hangul(ratio):
    """한글 문서 — 본문 글자의 30% 이상이 한글 음절 (카드의 정의)."""
    return ratio >= 0.30


def section_of(doc):
    """블록 번호 → 절 색인. `heights.frames` 와 같은 배정이다."""
    out = {}
    ordered = [(i, s) for i, s in enumerate(doc.sections) if s.at >= 0]
    tail = next(((i, s) for i, s in enumerate(doc.sections) if s.at < 0),
                None)
    for index in range(len(doc.body)):
        found = next(((i, s) for i, s in ordered if index <= s.at), None)
        if found is None:
            found = tail
        if found is not None:
            out[index] = found[0]
    return out


def has_glyph_gap(para, ir0):
    """하이퍼링크 · 인라인 `Sdt` 안에 공백 아닌 글자가 있는가 (F-96)."""
    for item in para.inlines:
        if isinstance(item, (ir0.Hyperlink, ir0.Sdt)) and \
                ir0.text_of(item).strip():
            return True
    return False


# ── 문서 하나의 분포 ────────────────────────────────────────────────────


def count_doc(doc, decls, ir0):
    """문서 하나의 셈 — `Counter`(키 → 문단 수 · 표 수 · 행 수 …)."""
    got = collections.Counter()
    owner = section_of(doc)
    gridded = set()
    if decls.grid_aligned:
        for index, sec in owner.items():
            kind, pitch, _ = decls.grids[sec]
            if kind in LINE_GRIDS and pitch > 0:
                gridded.add(index)
    else:
        got["grid_unaligned"] += 1
    for kind, pitch, chars in decls.grids:
        if kind in LINE_GRIDS and pitch > 0:
            got["grid_sections"] += 1
        if kind in ("linesAndChars", "snapToChars"):
            got["char_grid_sections"] += 1
    for index, block in enumerate(doc.body):
        for para, table in walk([block], ir0):
            decl = decls.para_decl(para, table)
            got["paras"] += 1
            if para.style.ident and para.style.ident not in decls.styles:
                got["pstyle_unknown"] += 1
            got["paras_in_table"] += table is not None
            got["line:%s" % decl.line[2]] += 1
            if decl.line[2] is not None:
                got["rule:%s" % decl.line[1]] += 1
                if decl.line[1] == "atLeast" and decl.line[0] is not None:
                    got["atleast_paras"] += 1
            got["before:%s" % decl.before[1]] += 1
            got["after:%s" % decl.after[1]] += 1
            if (decl.line[:2], decl.before[0], decl.after[0]) != (
                    decl.line_e[:2], decl.before_e[0], decl.after_e[0]):
                got["we_differ"] += 1
            if decl.ctx[0]:
                got["ctx_on:%s" % decl.ctx[1]] += 1
            for name, source in decl.extra:
                got["extra:%s:%s" % (name, source)] += 1
            if index in gridded:
                got["grid_paras"] += 1
                if not decl.snap[0]:
                    got["snap_off:%s" % decl.snap[1]] += 1
            for tag, ind in (("a", decl.ind_a), ("b", decl.ind_b)):
                (left, lsrc), (right, rsrc) = ind
                src = lsrc if (left or 0) > 0 else (rsrc if (right or 0) > 0
                                                    else None)
                got["ind_%s:%s" % (tag, src)] += 1
            if decl.ind_a != decl.ind_b:
                got["ind_ab_differ"] += 1
            got["numbered"] += decl.numbered
            if has_glyph_gap(para, ir0):
                got["glyph_gap_paras"] += 1
            wraps = sum(1 for item in para.inlines
                        if isinstance(item, ir0.Break)
                        and item.kind == "textWrapping")
            if wraps:
                got["br_paras"] += 1
                got["br_count"] += wraps
    for index, block in enumerate(doc.body):
        if getattr(block, "origin", "") == "textbox":
            got["textbox_blocks"] += 1
    for section in doc.sections:
        if section.columns > 1:
            got["multicol_sections"] += 1
    for table in tables_of(doc.body, ir0):
        got["tables"] += 1
        marg = decls.table_margins(table)
        sides = sorted({src for side, (w, src, k) in marg.items()
                        if side in ("left", "right") and w > 0})
        got["tmar:%s" % ("+".join(sides) if sides else None)] += 1
        if any(k not in ("dxa", "nil") for (w, src, k) in marg.values()):
            got["tmar_other_type"] += 1
        for row in table.rows:
            got["rows"] += 1
            told = row.props.get("trPr/trHeight")
            if told is not None and (to_int(told.get("val")) or 0) > 0:
                got["trh:%s" % (told.get("hRule") or "(없음)")] += 1
            for cell in row.cells:
                if cell.props.get("tcPr/tcMar") is not None:
                    got["tcmar_cells"] += 1
    got["missing_styles"] += sum(decls.missing.values())
    return got


# ── 표 ──────────────────────────────────────────────────────────────────


def _fmt_row(label, counts, docs, keys):
    return "  %-34s " % label + " · ".join(
        "%s %d문단/%d문서" % (name, counts[key], docs[key])
        for name, key in keys)


def distribution_lines(rows):
    """`rows` = `[(이름, 한글?, Counter)]` → 표 줄들. 전체와 한글 문서로."""
    out = []
    for title, pick in (("452경로 전체(변환된 문서)", lambda r: True),
                        ("한글 문서(본문 글자의 30% 이상이 한글 음절)",
                         lambda r: r[1])):
        chosen = [r for r in rows if pick(r)]
        counts = collections.Counter()
        docs = collections.Counter()
        for _, _, got in chosen:
            counts.update(got)
            for key, value in got.items():
                if value:
                    docs[key] += 1
        out.append("### %s — %d문서 · 문단 %d (표 안 %d) · 표 %d · 행 %d"
                   % (title, len(chosen), counts["paras"],
                      counts["paras_in_table"], counts["tables"],
                      counts["rows"]))
        def keys(prefix, sources=("direct", "style", "table", "defaults",
                                  None)):
            return [(SOURCE_NAMES[s], "%s:%s" % (prefix, s))
                    for s in sources]
        out.append(_fmt_row("㉠ 줄 간격(line·lineRule)의 출처", counts, docs,
                            keys("line")))
        out.append("  %-34s " % "   그 짝의 lineRule" + " · ".join(
            "%s %d문단/%d문서" % (r, counts["rule:" + r], docs["rule:" + r])
            for r in ("auto", "exact", "atLeast")))
        out.append(_fmt_row("㉡ 앞 간격(before)의 출처", counts, docs,
                            keys("before")))
        out.append(_fmt_row("㉡ 뒤 간격(after)의 출처", counts, docs,
                            keys("after")))
        out.append("  %-34s %d문단/%d문서"
                   % ("㉠㉡ 표 안 순서 W 와 E 가 갈리는 문단",
                      counts["we_differ"], docs["we_differ"]))
        out.append(_fmt_row("㉡ contextualSpacing 켬 (세기만)", counts, docs,
                            keys("ctx_on", ("direct", "style", "table",
                                            "defaults"))))
        out.append("  %-34s 절 %d (%d문서) · 그 절의 문단 %d (%d문서) · "
                   "격자 순서 어긋남 %d문서 · 글자 격자 절 %d (세기만)"
                   % ("㉢ 줄 격자(lines·linesAndChars)", counts["grid_sections"],
                      docs["grid_sections"], counts["grid_paras"],
                      docs["grid_paras"], docs["grid_unaligned"],
                      counts["char_grid_sections"]))
        out.append(_fmt_row("㉢ 그 문단 가운데 snapToGrid 끔", counts, docs,
                            keys("snap_off", ("direct", "style", "table",
                                              "defaults"))))
        out.append("  %-34s " % "㉣-1 trHeight 선언 행(val>0)" + " · ".join(
            "%s %d행/%d문서" % (r, counts["trh:" + r], docs["trh:" + r])
            for r in ("exact", "atLeast", "auto", "(없음)")))
        out.append("  %-34s " % "㉣-2 표의 좌우 칸 여백 출처" + " · ".join(
            "%s %d표/%d문서" % (name, counts["tmar:" + key],
                               docs["tmar:" + key])
            for name, key in (("표 직접", "direct"), ("표 스타일", "style"),
                              ("기본 표 스타일", "table_default"),
                              ("직접+스타일", "direct+style"),
                              ("직접+기본", "direct+table_default"),
                              ("없음", "None")))
                   + " · tcMar 있는 칸 %d (%d문서) · dxa·nil 밖 종류 %d표"
                   % (counts["tcmar_cells"], docs["tcmar_cells"],
                      counts["tmar_other_type"]))
        out.append("  %-34s %d문단/%d문서"
                   % ("㉤-1 하이퍼링크·인라인 Sdt 에 글자", counts[
                       "glyph_gap_paras"], docs["glyph_gap_paras"]))
        for tag, name in (("a", "A 번호>스타일"), ("b", "B 스타일>번호")):
            out.append(_fmt_row("㉤-2 들여쓰기(좌우>0) 출처 %s" % name, counts,
                                docs, keys("ind_" + tag,
                                           ("direct", "numbering", "style",
                                            "table", "defaults", None))))
        out.append("  %-34s %d문단/%d문서 · 번호 문단 %d"
                   % ("㉤-2 A 와 B 가 갈리는 문단", counts["ind_ab_differ"],
                      docs["ind_ab_differ"], counts["numbered"]))
        out.append("  그 밖(세기만): 다단 절 %d (%d문서) · 줄바꿈 w:br 든 문단 %d "
                   "(%d문서 · w:br %d) · 본문 흐름에 펼친 글상자 블록 %d (%d문서)"
                   % (counts["multicol_sections"], docs["multicol_sections"],
                      counts["br_paras"], docs["br_paras"],
                      counts["br_count"], counts["textbox_blocks"],
                      docs["textbox_blocks"]))
        extra = sorted(k for k in counts if k.startswith("extra:"))
        out.append("  세기만: " + " · ".join(
            "%s %d문단" % (k[len("extra:"):], counts[k]) for k in extra))
        out.append("  styles.xml 에 없는 pStyle 을 단 문단 %d (기본 문단 스타일로 "
                   "읽었다) · 사슬이 없는 스타일을 가리키는 자리 %d"
                   % (counts["pstyle_unknown"], counts["missing_styles"]))
        out.append("")
    return out


def main():
    if len(ARGV) != 2:
        raise SystemExit("쓰는 법: q124_decls.py --src S --tree T 목록")
    import q111_common as C
    C.check_import(SRC)
    from word2md import ir0, parse
    print("적재: %s" % parse.__file__, file=sys.stderr)
    paths = sorted(C.read_paths(ARGV[1]),
                   key=lambda p: unicodedata.normalize("NFC", p))
    rows = []
    failed = []
    for path in paths:
        try:
            doc = parse.parse(path)
        except Exception as exc:  # noqa: BLE001 — 문서별로 남긴다
            failed.append((unicodedata.normalize("NFC", path),
                           type(exc).__name__))
            continue
        with zipfile.ZipFile(path) as zf:
            decls = Decls(zf, doc.sections)
        ratio, _ = hangul_ratio(doc, ir0)
        rows.append((path, is_hangul(ratio), count_doc(doc, decls, ir0)))
    out = ["# Q-124 선언 분포 — 묶음 해시 %s" % TREE,
           "목록 %d · 변환 %d · 건너뜀 %d (%s)"
           % (len(paths), len(rows), len(failed),
              ", ".join("%s %s" % f for f in failed)), ""]
    out.extend(distribution_lines(rows))
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
