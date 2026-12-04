# -*- coding: utf-8 -*-
"""L-1 — **보이는 선 없는 표**. 측정 전용. 일꾼이다.

## 실효 테두리의 합성

지시가 준 정의다 — 약한 쪽에서 강한 쪽으로 덮어 간다.

    ① 표 스타일   styles.xml 의 w:style/w:tblPr/w:tblBorders
                  (`w:basedOn` 사슬을 끝까지 따라가 겹친다)
    ② 표 선언     w:tbl/w:tblPr/w:tblBorders
    ③ 칸 선언     w:tc/w:tcPr/w:tcBorders

`w:tblStyle` 도 `w:tblBorders` 도 없으면 **기본 표 스타일**(테두리 없음)을
따른다 — 둘 다 없으면 ①②가 빈 묶음이므로 자동으로 그렇게 된다.

**조기 반환을 두지 않는다.** 표가 선을 선언하고 모든 칸이 그것을 `none` 으로
덮는 경우가 있기 때문이다. ②에서 `any()` 로 참을 돌려주면 그 표를 "선 있음"
으로 잘못 때린다. 그래서 칸마다 ①②③을 겹친 뒤에 판정한다. 칸이 없는 표만
①②로 판정한다.

## 쓰지 않는 것 — `w:tblStylePr`

표 스타일의 **조건 서식**(`firstRow`·`lastRow`·`band1Vert` 따위)은 지시의
정의에 없으므로 판정에 쓰지 않는다. 다만 **무시한 양을 센다** — 조건 서식이
선을 주는 스타일을 참조하는 표의 수를 따로 내므로, 정의의 사각이 얼마인지
수치로 보인다.

## 눈금선과 점선 테두리

Word 의 **눈금선**(`w:tblLook` 과 무관한 화면 보조선)은 OOXML 에 테두리로
적히지 않는다. `w:val="dotted"`·`"dashed"` 는 **실제 점선 테두리**이고
`none`·`nil` 이 아니므로 "선 있음" 이다. 둘을 가르려면 `val` 을 그대로
보고해야 해서 변마다 `val` 을 남긴다.
"""
from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                        # noqa: E402
from word2md import grid as _grid                          # noqa: E402
from word2md import ir0, parse                             # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
import canon_worker as C                                   # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
SIDES = ("top", "left", "bottom", "right", "insideH", "insideV")
BLANK = ("none", "nil", "")


def _edges_xml(node):
    """XML 쪽 테두리 묶음 → {변: val}. 없는 변은 담지 않는다."""
    out = {}
    if node is None:
        return out
    for side in SIDES:
        got = node.find(W + side)
        if got is not None:
            out[side] = got.get(W + "val", "")
    return out


def _edges_prop(props, key):
    """IR₀ 의 `Prop` 쪽 테두리 묶음 → {변: val}."""
    prop = props.get(key)
    out = {}
    if prop is None:
        return out
    for name, child in prop.children:
        if name in SIDES:
            out[name] = child.get("val", "")
    return out


def style_borders(src):
    """`styleId` → (전체 표 테두리, 조건 서식이 선을 주는가).

    `w:basedOn` 사슬을 뿌리에서 잎 쪽으로 겹친다. 사슬이 끊겨도(깨진 스타일
    정의 — `AGENTS.md` §10) 있는 것까지만 쓰고 멈춘다.
    """
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return {}, {}
            root = ET.fromstring(zf.read("word/styles.xml"))
    except BaseException:                               # noqa: BLE001
        return {}, {}
    raw, cond, based = {}, {}, {}
    for style in root.findall(W + "style"):
        ident = style.get(W + "styleId", "")
        raw[ident] = _edges_xml(style.find(W + "tblPr/" + W + "tblBorders"))
        extra = {}
        for part in style.findall(W + "tblStylePr"):
            extra.update(_edges_xml(part.find(W + "tblPr/" + W
                                              + "tblBorders")))
            extra.update(_edges_xml(part.find(W + "tcPr/" + W + "tcBorders")))
        cond[ident] = any(v not in BLANK for v in extra.values())
        parent = style.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val", "")
    out, flag = {}, {}
    for ident in sorted(raw):
        chain, cursor, seen = [], ident, set()
        while cursor and cursor in raw and cursor not in seen:
            seen.add(cursor)
            chain.append(cursor)
            cursor = based.get(cursor, "")
        merged = {}
        for step in reversed(chain):
            merged.update(raw[step])
        out[ident] = merged
        flag[ident] = any(cond.get(step, False) for step in chain)
    return out, flag


def effective(table, styles):
    """(보이는 선이 있는가, 선을 준 층, 보이는 변의 `val` 모음).

    층은 `style`·`table`·`cell` 이다 — 겹친 결과에서 **그 변의 값을 마지막으로
    정한 층**을 적는다.
    """
    base_style = styles.get(table.style.ident, {})
    base_table = _edges_prop(table.props, "tblPr/tblBorders")
    vals, where = {}, set()

    def judge(layers):
        got, src = {}, {}
        for name, layer in layers:
            for side, val in layer.items():
                got[side] = val
                src[side] = name
        hit = {side: val for side, val in got.items() if val not in BLANK}
        return hit, {src[side] for side in hit}

    cells = [cell for row in table.rows for cell in row.cells]
    if not cells:
        hit, src = judge((("style", base_style), ("table", base_table)))
        return bool(hit), sorted(src), hit
    for cell in cells:
        hit, src = judge((("style", base_style), ("table", base_table),
                          ("cell", _edges_prop(cell.props, "tcPr/tcBorders"))))
        vals.update(hit)
        where |= src
    return bool(vals), sorted(where), vals


def head_text(table, rows=3):
    """첫 `rows` 행의 칸 글자. 격자가 아니라 **원문 칸**을 그대로 본다."""
    out = []
    for row in table.rows[:rows]:
        out.append([C.cell_text(cell).strip()[:40] for cell in row.cells])
    return out


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    styles, cond = style_borders(src)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        seen, where, vals = effective(table, styles)
        shape = _canon.analyze(table)
        body = [n for n, role in enumerate(label.roles) if role == "body"]
        item = {
            "path": label.path,
            "d1": label.kind,
            "canon": label.canon,
            "rows": len(table.rows),
            "logical": label.logical,
            "body": body,
            "edge": list(label.edge),
            "full": list(label.full),
            "visible": seen,
            "where": where,
            "vals": sorted(set(vals.values())),
            "style": table.style.ident,
            "cond": bool(cond.get(table.style.ident, False)),
            "bad": list(shape.note[:2]),
            "grid": ["".join(line) for line in shape.grid],
            "sigs": list(shape.sigs),
            "head": head_text(table),
        }
        got["tables"].append(item)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
