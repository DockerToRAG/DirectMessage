# -*- coding: utf-8 -*-
"""머리 판정의 근거 등급 — 문서 하나를 재는 일꾼.
기준은 `05_external/HEADER_CRITERION.md` 다. **제품 코드를 바꾸지 않는다.**"""
from __future__ import annotations

import collections
import json
import os
import sys
import unicodedata
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import grid, ir0, parse                       # noqa: E402
from word2md.dla import pipeline, stats, walk              # noqa: E402
from word2md.dla import tables as _tables                  # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
W15 = "{http://schemas.microsoft.com/office/word/2012/wordml}"


# ── 글자 ──────────────────────────────────────────────────────────
def cell_text(cell) -> str:
    out = []
    for block in cell.blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    out.append(cell_text(inner))
        elif isinstance(block, ir0.Sdt):
            for inner in block.blocks:
                if isinstance(inner, ir0.Paragraph):
                    out.append(inner.text)
    return "".join(out)


def filled(cell) -> bool:
    return bool(cell_text(cell).strip())


# ── 등급 3 자료형 ─────────────────────────────────────────────────
def kind(text: str) -> str:
    """`수치` · `글자` · `빈` (기준 §3-1). 낱말 목록을 쓰지 않는다."""
    digits = letters = 0
    for char in text:
        cat = unicodedata.category(char)
        if cat.startswith("N"):
            digits += 1
        elif cat.startswith("L"):
            letters += 1
    if not digits and not letters:
        return "빈"
    return "수치" if digits >= letters else "글자"


# ── 표 스타일 (styles.xml 직접 · 기준 §10) ────────────────────────
def _gives(node) -> dict:
    """그 조건부 서식 블록이 **실제로 주는** 서식."""
    if node is None:
        return {}
    bold = node.find(W + "rPr/" + W + "b") is not None
    shd = node.find(W + "tcPr/" + W + "shd")
    fill = shd.get(W + "fill", "") if shd is not None else ""
    border = node.find(W + "tcPr/" + W + "tcBorders") is not None
    got = {}
    if bold:
        got["bold"] = True
    if fill and fill not in ("auto", "nil", ""):
        got["fill"] = fill
    if border:
        got["border"] = True
    return got


def styles_map(src) -> dict:
    """styleId → {조건: 주는 서식}. `basedOn` 사슬을 끝까지 따라간다."""
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return {}
            root = ET.fromstring(zf.read("word/styles.xml"))
    except (zipfile.BadZipFile, ET.ParseError, KeyError):
        return {}
    raw, based = {}, {}
    for style in root.findall(W + "style"):
        ident = style.get(W + "styleId", "")
        here = {"wholeTable": _gives(style)}
        for block in style.findall(W + "tblStylePr"):
            here[block.get(W + "type", "")] = _gives(block)
        raw[ident] = here
        parent = style.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val", "")
    out = {}
    for ident in sorted(raw):
        merged, seen, cursor = {}, set(), ident
        chain = []
        while cursor and cursor in raw and cursor not in seen:
            seen.add(cursor)
            chain.append(cursor)
            cursor = based.get(cursor, "")
        for step in reversed(chain):          # 부모 → 자식 순으로 덮는다
            for cond, got in raw[step].items():
                merged.setdefault(cond, {}).update(got)
        out[ident] = merged
    return out


def look(table) -> dict:
    """`w:tblLook` — 새 표기와 옛 16진 비트마스크 둘 다 읽는다."""
    prop = table.props.get("tblPr/tblLook")
    if prop is None:
        return {}
    got = {}
    for name in ("firstRow", "firstColumn", "lastRow", "lastColumn",
                 "noHBand", "noVBand"):
        value = prop.get(name, "")
        if value:
            got[name] = value not in ("0", "false")
    if "firstRow" not in got:
        raw = prop.get("val", "")
        try:
            bits = int(raw, 16)
        except (TypeError, ValueError):
            bits = 0
        got["firstRow"] = bool(bits & 0x0020)
        got["firstColumn"] = bool(bits & 0x0080)
        got["noHBand"] = bool(bits & 0x0200)
    return got


# ── 등급 2 서식 벡터 ──────────────────────────────────────────────
def shade(cell, table, style, place, rows, band_off) -> tuple:
    """(음영 있음, 줄무늬에서만 왔는가). 기준 §2-1 · §2-2."""
    shd = cell.props.get("tcPr/shd")
    if shd is not None:
        fill = shd.get("fill", "auto")
        if fill not in ("auto", "nil", ""):
            return (True, False)
        if shd.val not in ("clear", "nil", ""):
            return (True, False)
    cond = style.get(table.style.ident, {})
    if cond.get("wholeTable", {}).get("fill"):
        return (True, False)
    band = cond.get("band1Horz", {}).get("fill") or \
        cond.get("band2Horz", {}).get("fill")
    if band and not band_off:
        return (True, True)                   # 줄무늬에서만 왔다
    return (False, False)


def vector(cell, table, style, place, rows, band_off, jc_of=None) -> tuple:
    para = [b for b in cell.blocks
            if isinstance(b, ir0.Paragraph) and b.text.strip()]
    bold = bool(para) and all(stats.para_bold(p) for p in para)
    size = stats.para_size(para[0]) if para else None
    jc = None
    get = jc_of or (lambda q: (q.props.get("pPr/jc").val
                               if q.props.get("pPr/jc") is not None else None))
    marks = {get(p) for p in para}
    if len(marks) == 1:
        jc = marks.pop()
    on, only_band = shade(cell, table, style, place, rows, band_off)
    if only_band:
        on = False                            # §2-2 줄무늬를 뺀다
    return (bold, on, jc, size)


# ── 등급 판정 ─────────────────────────────────────────────────────
def row_each(table, roles, style, band_off):
    """등급 1·2·3 을 **독립으로** 낸다 — `(머리 행 수, 사유)` 셋.

    충돌을 보려면 승자만 내서는 안 된다 (지시 §2). 0 은 침묵이다.
    """
    one = _g1_row(table, roles, style)
    two = _g2_row(table, roles, style, band_off)
    three = _g3_row(table, roles)
    return one, two, three


def grade_row(table, roles, style, band_off):
    """(등급, 머리 행 수, 사유). **위가 우선이다** (기준 §0)."""
    one, two, three = row_each(table, roles, style, band_off)
    for grade, (rows_n, why) in ((1, one), (2, two), (3, three)):
        if rows_n:
            return (grade, rows_n, why)
    return (4, 0, "침묵")


def _g1_row(table, roles, style):
    body = [i for i, r in enumerate(roles) if r == "body"]
    if not body:
        return (0, "본문 행이 없다")

    # 등급 1 — tblHeader
    lead = 0
    for index in body:
        prop = table.rows[index].props.get("trPr/tblHeader")
        if prop is not None and prop.val not in ("0", "false"):
            lead += 1
        else:
            break
    if lead:
        return (lead, "tblHeader %d행" % lead)
    got = look(table)
    cond = style.get(table.style.ident, {})
    if got.get("firstRow") and cond.get("firstRow"):
        return (1, "tblLook firstRow + 스타일 %s"
                % ",".join(sorted(cond["firstRow"])))
    return (0, "침묵")


def _g2_row(table, roles, style, band_off, head=None, jc_of=None):
    """등급 2. `head` 를 주면 **그 행들을 머리로 고정**해 조건만 본다 (M1).

    `jc_of` 를 주면 가로 정렬을 그 함수로 얻는다 — 기본은 `pPr/jc` **직접
    선언**이고, M3 이 실효 정렬로 다시 재려고 넘긴다. **조건식은 같다.**
    """
    body = [i for i, r in enumerate(roles) if r == "body"]
    if not body:
        return (0, "본문 행이 없다")

    def vec(index):
        got = [vector(c, table, style, index, roles, band_off, jc_of)
               for c in table.rows[index].cells if filled(c)]
        return got

    if head is not None:
        want = [i for i in head if i in body]
        rest = [i for i in body if i not in set(want)]
        if not want or not rest:
            return (0, "머리 또는 본문이 비었다")
        for index in want:
            here = vec(index)
            if len(here) < 2 or len(set(here)) != 1:
                return (0, "머리 행 안에서 f 가 다르거나 칸이 2개 미만")
        under = vec(rest[0])
        if not under:
            return (0, "본문 첫 행에 내용이 없다")
        tally = collections.Counter(under)
        top = max(tally.values())
        base = next(v for v in under if tally[v] == top)
        if all(vec(i)[0] != base for i in want):
            return (len(want), "서식 대비 %d행 (선언 고정)" % len(want))
        return (0, "머리와 본문의 f 가 같다")

    best = 0
    for size in range(1, len(body)):
        head, rest = body[:size], body[size:]
        if not rest:
            break
        ok = True
        for index in head:
            here = vec(index)
            if len(here) < 2 or len(set(here)) != 1:
                ok = False
                break
        if not ok:
            continue
        under = vec(rest[0])
        if not under:
            continue
        tally = collections.Counter(under)
        top = max(tally.values())
        base = next(v for v in under if tally[v] == top)
        if all(vec(i)[0] != base for i in head):
            best = size
    if best:
        return (best, "서식 대비 %d행" % best)
    return (0, "침묵")


def _g3_row(table, roles, head=None):
    """등급 3. `head` 를 주면 **본문을 그 뒤로** 두고 머리 첫 행을 쓴다 (M1).

    기준 §3-2 가 "첫 행" 으로 쓰여 있으므로, 선언된 머리가 여러 행이면
    **그 첫 행**을 본다. **조건식은 같다.**
    """
    body = [i for i, r in enumerate(roles) if r == "body"]
    if not body:
        return (0, "본문 행이 없다")
    if head is not None:
        want = [i for i in head if i in body]
        rest = [i for i in body if i not in set(want)]
        if not want or not rest:
            return (0, "머리 또는 본문이 비었다")
        body = [want[0]] + rest
    shape = grid.layout(table, body)
    if shape and shape[0]:
        width = len(shape[0])
        numeric, broken = 0, 0
        for column in range(width):
            got = []
            for line in shape[1:]:
                cell = line[column] if column < len(line) else None
                got.append(kind(cell_text(cell)) if cell is not None else "빈")
            live = [k for k in got if k != "빈"]
            if not live or any(k != "수치" for k in live):
                continue
            top = shape[0][column] if column < len(shape[0]) else None
            if top is not None and kind(cell_text(top)) == "글자":
                numeric += 1
            else:
                broken += 1
        if numeric and not broken:
            return (1, "수치 열 %d개" % numeric)
    return (0, "침묵")


def grade_col(table, roles, style, band_off, head_rows):
    body = [i for i, r in enumerate(roles) if r == "body"][head_rows:]
    if not body:
        return (4, "본문 행이 없다")
    got = look(table)
    cond = style.get(table.style.ident, {})
    if got.get("firstColumn") and cond.get("firstCol"):
        return (1, "tblLook firstColumn + 스타일")
    shape = grid.layout(table, body)
    if not shape or not shape[0]:
        return (4, "격자 없음")
    width = len(shape[0])
    if width < 2:
        return (4, "열이 하나")
    first, other = [], []
    for line in shape:
        for column in range(width):
            cell = line[column] if column < len(line) else None
            if cell is None or not filled(cell):
                continue
            got2 = vector(cell, table, style, 0, roles, band_off)
            (first if column == 0 else other).append(got2)
    if first and other and len(set(first)) == 1 and \
            set(first).isdisjoint(set(other)):
        return (2, "첫 열 서식 대비")
    rows_n = len(shape)
    if rows_n >= 2:
        numeric, broken = 0, 0
        for place in range(rows_n):
            line = shape[place]
            got3 = []
            for column in range(1, width):
                cell = line[column] if column < len(line) else None
                got3.append(kind(cell_text(cell)) if cell is not None else "빈")
            live = [k for k in got3 if k != "빈"]
            if not live or any(k != "수치" for k in live):
                continue
            head = line[0] if line else None
            if head is not None and kind(cell_text(head)) == "글자":
                numeric += 1
            else:
                broken += 1
        if numeric and not broken:
            return (3, "수치 행 %d개" % numeric)
    return (4, "침묵")


# ── 메타데이터 (원문 XML) ─────────────────────────────────────────
def meta(src) -> dict:
    out = collections.Counter()
    alias = collections.Counter()
    tag = collections.Counter()
    hangul = letters = 0
    try:
        with zipfile.ZipFile(src) as zf:
            name = next((n for n in zf.namelist()
                         if n.startswith("word/")
                         and n.endswith("document.xml")), None)
            if name is None:
                return {"tally": {}, "alias": {}, "tag": {}, "hangul": 0.0}
            data = zf.read(name)
            root = ET.fromstring(data)
    except (zipfile.BadZipFile, ET.ParseError, KeyError):
        return {"tally": {}, "alias": {}, "tag": {}, "hangul": 0.0}

    for node in root.iter(W + "t"):
        for char in (node.text or ""):
            if not unicodedata.category(char).startswith("L"):
                continue
            letters += 1
            code = ord(char)
            if (0xAC00 <= code <= 0xD7A3 or 0x1100 <= code <= 0x11FF
                    or 0x3130 <= code <= 0x318F):
                hangul += 1

    parent = {c: p for p in root.iter() for c in p}

    def in_table(node):
        cursor = parent.get(node)
        while cursor is not None:
            if cursor.tag == W + "tbl":
                return True
            cursor = parent.get(cursor)
        return False

    for tbl in root.iter(W + "tbl"):
        out["표"] += 1
        if tbl.find(W + "tr/" + W + "trPr/" + W + "tblHeader") is not None:
            out["tblHeader 표"] += 1
        if tbl.find(W + "tblPr/" + W + "tblCaption") is not None:
            out["tblCaption 표"] += 1
        if tbl.find(W + "tblPr/" + W + "tblDescription") is not None:
            out["tblDescription 표"] += 1
    for node in root.iter(W + "sdt"):
        if not in_table(node):
            continue
        out["표 안 sdt"] += 1
        pr = node.find(W + "sdtPr")
        if pr is None:
            continue
        got = pr.find(W + "alias")
        if got is not None:
            alias[got.get(W + "val", "")] += 1
        got = pr.find(W + "tag")
        if got is not None:
            tag[got.get(W + "val", "")] += 1
        if pr.find(W + "dataBinding") is not None:
            out["표 안 dataBinding"] += 1
        if pr.find(W15 + "repeatingSection") is not None:
            out["repeatingSection"] += 1
        if pr.find(W15 + "repeatingSectionItem") is not None:
            out["repeatingSectionItem"] += 1
    for node in root.iter(W + "instrText"):
        if "MERGEFIELD" in (node.text or "") and in_table(node):
            out["표 안 MERGEFIELD"] += 1
    for node in root.iter(W + "ffData"):
        if in_table(node):
            out["표 안 ffData"] += 1
    return {"tally": dict(out), "alias": dict(alias), "tag": dict(tag),
            "hangul": (1.0 * hangul / letters) if letters else 0.0}


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src)}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    style = styles_map(src)
    got["meta"] = meta(src)
    got["tables"] = []
    for label in labels.tables:
        if label.kind != "data":
            continue
        table = sites.get(label.path)
        roles = tuple(label.roles or ())
        if table is None or len(roles) != len(table.rows):
            continue
        band_off = bool(look(table).get("noHBand"))
        one, two, three = row_each(table, roles, style, band_off)
        rgrade, rows_n, rwhy = grade_row(table, roles, style, band_off)
        cgrade, cwhy = grade_col(table, roles, style, band_off, rows_n)
        body = [i for i, r in enumerate(roles) if r == "body"]
        counts = [len(table.rows[i].cells) for i in body]
        got["tables"].append({
            "path": label.path,
            "row_grade": rgrade, "head_rows": rows_n, "row_why": rwhy,
            "g1": one[0], "g2": two[0], "g3": three[0],
            "g1_why": one[1], "g2_why": two[1], "g3_why": three[1],
            "col_grade": cgrade, "col_why": cwhy,
            "header_row": bool(stats.header_row(table)),
            "rows": len(table.rows), "body": len(body),
            "cols": grid.width(table),
            "pair": bool(counts) and all(n == 2 for n in counts),
            "chars": sum(len(cell_text(c)) for r in table.rows
                         for c in r.cells),
            "first": [cell_text(c).strip()[:48]
                      for c in (table.rows[body[0]].cells if body else [])],
            "second": [cell_text(c).strip()[:48]
                       for c in (table.rows[body[1]].cells
                                 if len(body) > 1 else [])],
            "third": [cell_text(c).strip()[:48]
                      for c in (table.rows[body[2]].cells
                                if len(body) > 2 else [])],
        })
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
