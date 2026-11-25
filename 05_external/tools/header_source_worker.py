# -*- coding: utf-8 -*-
"""M1·M3 의 일꾼. 판정은 `header_worker` 의 함수를 **그대로** 쓴다."""
from __future__ import annotations

import collections
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import parse                                 # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402
import header_worker as H                                  # noqa: E402

W = H.W


def jc_map(src):
    """styleId → `pPr/jc`. `basedOn` 사슬과 `docDefaults` 를 합성한다 (M3)."""
    try:
        with zipfile.ZipFile(src) as zf:
            if "word/styles.xml" not in zf.namelist():
                return {}, None
            root = ET.fromstring(zf.read("word/styles.xml"))
    except (zipfile.BadZipFile, ET.ParseError, KeyError):
        return {}, None
    raw, based = {}, {}
    for style in root.findall(W + "style"):
        ident = style.get(W + "styleId", "")
        got = style.find(W + "pPr/" + W + "jc")
        raw[ident] = got.get(W + "val") if got is not None else None
        parent = style.find(W + "basedOn")
        if parent is not None:
            based[ident] = parent.get(W + "val", "")
    out = {}
    for ident in sorted(raw):
        cursor, seen = ident, set()
        value = None
        while cursor and cursor in raw and cursor not in seen:
            seen.add(cursor)
            if raw[cursor] is not None:
                value = raw[cursor]
                break
            cursor = based.get(cursor, "")
        out[ident] = value
    got = root.find(W + "docDefaults/" + W + "pPrDefault/" + W + "pPr/"
                    + W + "jc")
    return out, (got.get(W + "val") if got is not None else None)


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src)}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    style = H.styles_map(src)
    book, fallback = jc_map(src)
    tally = collections.Counter()

    def jc_eff(para):
        prop = para.props.get("pPr/jc")
        if prop is not None:
            tally["직접"] += 1
            return prop.val
        ident = para.style.ident
        if ident and book.get(ident):
            tally["문단 스타일"] += 1
            return book[ident]
        if fallback:
            tally["docDefaults"] += 1
            return fallback
        tally["없음"] += 1
        return None

    def jc_src(table, rows):
        out = set()
        for index in rows:
            for cell in table.rows[index].cells:
                for block in cell.blocks:
                    text = getattr(block, "text", "")
                    if not getattr(block, "inlines", None) or not text.strip():
                        continue
                    if block.props.get("pPr/jc") is not None:
                        out.add("직접")
                    elif block.style.ident and book.get(block.style.ident):
                        out.add("문단 스타일")
                    elif fallback:
                        out.add("docDefaults")
        return sorted(out)

    declared, tables = [], []
    for label in labels.tables:
        table = sites.get(label.path)
        roles = tuple(label.roles or ())
        if table is None or len(roles) != len(table.rows):
            continue
        band_off = bool(H.look(table).get("noHBand"))
        head = []
        for index, row in enumerate(table.rows):
            prop = row.props.get("trPr/tblHeader")
            if prop is not None and prop.val not in ("0", "false"):
                head.append(index)
        if head:
            a_n, a_why = H._g2_row(table, roles, style, band_off, head)
            b_n, b_why = H._g3_row(table, roles, head)
            declared.append({
                "path": label.path, "kind": label.kind,
                "head_n": len(head), "head": head,
                "a": bool(a_n), "a_why": a_why,
                "b": bool(b_n), "b_why": b_why,
                "head_text": " | ".join(
                    H.cell_text(c).strip()
                    for c in table.rows[head[0]].cells)[:80],
            })
        if label.kind != "data":
            continue
        g2, _ = H._g2_row(table, roles, style, band_off)
        g2e, _ = H._g2_row(table, roles, style, band_off, None, jc_eff)
        body = [i for i, r in enumerate(roles) if r == "body"]
        tables.append({"path": label.path, "g2": g2, "g2_eff": g2e,
                       "jc_from": jc_src(table, body)})
    got["declared"] = declared
    got["tables"] = tables
    got["jc_tally"] = dict(tally)
    for item in got["tables"]:
        item["jc_tally"] = {}
    if got["tables"]:
        got["tables"][0]["jc_tally"] = dict(tally)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                  # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
