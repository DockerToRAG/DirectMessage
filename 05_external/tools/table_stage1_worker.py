# -*- coding: utf-8 -*-
"""표 처리 1단계 측정 — 문서 하나를 재는 일꾼. 기준은
`05_external/TABLE_STAGE1_CRITERION.md` 다."""
import collections
import json
import os
import sys
import xml.etree.ElementTree as ET
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(
    os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, ir0, parse                       # noqa: E402
from word2md.dla import pipeline, stats, walk              # noqa: E402

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


# ── 1-4 빈 행 · 글자 ──────────────────────────────────────────────
def cell_text(cell_or_blocks):
    blocks = (cell_or_blocks.blocks if isinstance(cell_or_blocks, ir0.Cell)
              else cell_or_blocks)
    out = []
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            out.append(block.text)
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    out.append(cell_text(inner))
        elif isinstance(block, ir0.Sdt):
            out.append(cell_text(block.blocks))
    return "".join(out)


def has_picture(blocks):
    for block in blocks:
        if isinstance(block, ir0.Paragraph):
            if any(isinstance(i, (ir0.Drawing, ir0.Chart))
                   for i in block.inlines):
                return True
        elif isinstance(block, ir0.Sdt):
            if has_picture(block.blocks):
                return True
        elif isinstance(block, ir0.Table):
            for row in block.rows:
                for inner in row.cells:
                    if has_picture(inner.blocks):
                        return True
    return False


def has_table(blocks):
    return any(isinstance(b, ir0.Table) for b in blocks)


def cell_empty(cell):
    return not (cell_text(cell).strip() or has_picture(cell.blocks)
                or has_table(cell.blocks))


# ── 1-9 머리꼴 행 ─────────────────────────────────────────────────
def shaded(cell):
    shd = cell.props.get("tcPr/shd")
    if shd is None:
        return False
    return not (shd.get("fill", "auto") in ("auto", "")
                and shd.val in ("clear", "nil", ""))


def bold(cell):
    paras = [b for b in cell.blocks
             if isinstance(b, ir0.Paragraph) and b.text.strip()]
    return bool(paras) and all(stats.para_bold(p) for p in paras)


def heady(row):
    prop = row.props.get("trPr/tblHeader")
    if prop is not None and prop.val not in ("0", "false"):
        return True
    filled = [c for c in row.cells if not cell_empty(c)]
    return bool(filled) and all(bold(c) or shaded(c) for c in filled)


# ── 1-1 격자 좌표 ─────────────────────────────────────────────────
def int_prop(props, key):
    prop = props.get(key)
    if prop is None:
        return 0
    try:
        return int(prop.val or "0")
    except (TypeError, ValueError):
        return 0


def coords(table):
    rows, extent = [], 0
    for row in table.rows:
        before = int_prop(row.props, "trPr/gridBefore")
        after = int_prop(row.props, "trPr/gridAfter")
        cursor, cells = before, []
        for cell in row.cells:
            cells.append((cursor, cursor + cell.grid_span, cell))
            cursor += cell.grid_span
        extent = max(extent, cursor + after)
        rows.append({"before": before, "after": after, "cells": cells,
                     "row": row, "empty": all(cell_empty(c)
                                              for c in row.cells)})
    width = max(len(table.grid), extent)
    return rows, width, len(table.grid), extent


def analyze(table):
    rows, width, declared, extent = coords(table)
    full = [i for i, r in enumerate(rows)
            if len(r["cells"]) == 1 and r["cells"][0][0] == 0
            and r["cells"][0][1] == width and width > 0]
    fullset = set(full)

    pieces, run = [], []
    for i in range(len(rows)):
        if i in fullset:
            if run:
                pieces.append(run)
            run = []
        else:
            run.append(i)
    if run:
        pieces.append(run)

    out = {"grid_width": width, "declared": declared, "extent": extent,
           "rows": len(rows),
           "empty_rows": sum(1 for r in rows if r["empty"]),
           "full": len(full),
           "full_empty": sum(1 for i in full if rows[i]["empty"]),
           "pieces": [], "fake": 0, "fake_chars": 0, "span_gt1": 0}

    for cols in pieces:
        live = [i for i in cols if not rows[i]["empty"]]
        marks = sorted({b for i in live for (s, e, _) in rows[i]["cells"]
                        for b in (s, e)})
        index = {b: n for n, b in enumerate(marks)}
        sigs, info = [], []
        for i in live:
            sig = tuple((index[s], index[e]) for (s, e, _) in rows[i]["cells"])
            sigs.append(sig)
            info.append(i)
            for (s, e, cell) in rows[i]["cells"]:
                span = index[e] - index[s]
                if cell.grid_span > 1:
                    out["span_gt1"] += 1
                if cell.grid_span > 1 and span == 1:
                    out["fake"] += 1
                    out["fake_chars"] += ((cell.grid_span - 1)
                                          * len(cell_text(cell)))

        tally = collections.Counter(sigs)
        meaning = any(v >= 2 for v in tally.values())
        body_sig = None
        if sigs:
            best = max(tally.values())
            for sig in sigs:                     # 동점은 먼저 나온 것
                if tally[sig] == best:
                    body_sig = sig
                    break

        head = 0
        for i in live:
            if heady(rows[i]["row"]):
                head += 1
            else:
                break
        corner = False
        if head == 0 and live:
            cells = rows[live[0]]["cells"]
            if (len(cells) >= 2 and cell_empty(cells[0][2])
                    and all(not cell_empty(c) for (_, _, c) in cells[1:])):
                head, corner = 1, True

        tail = 0
        for n in range(len(sigs) - 1, head - 1, -1):
            if sigs[n] != body_sig:
                tail += 1
            else:
                break

        out["pieces"].append({
            "rows": len(cols), "live": len(live), "cols": max(0, len(marks) - 1),
            "meaning": meaning, "head": head, "corner": corner, "tail": tail,
            "sigs": len(tally),
            "head_text": [cell_text(c).strip()[:40]
                           for (_, _, c) in rows[live[0]]["cells"]] if live else [],
            "tail_text": [cell_text(rows[i]["cells"][0][2]).strip()[:60]
                          for i in info[len(sigs) - tail:]] if tail else [],
        })
    return out


# ── 현재 Emit 의 표 본문 칸 ───────────────────────────────────────
def current_cells(table):
    grid = emit._grid(table)
    return [[("" if cell is None else cell_text(cell)) for cell in line]
            for line in grid]


def picture_repeat(table):
    """현재 Emit 이 **그림을 몇 칸에 되풀이하는가.**

    `vMerge=continue` 칸 자체는 비어 있다 — 그림은 `restart` 칸에 있고
    `_grid`(`emit.py:526`)가 위 칸을 끌어내린다. 그래서 `continue` 칸의
    내용을 보면 0 이 나온다. **격자 슬롯**을 세야 한다.
    """
    grid = emit._grid(table)
    slots = collections.Counter()
    for line in grid:
        for cell in line:
            if cell is not None and has_picture(cell.blocks):
                slots[id(cell)] += 1
    vsrc = sum(1 for row in table.rows for c in row.cells
               if c.v_merge == "restart" and has_picture(c.blocks))
    return {"cells": len(slots), "slots": sum(slots.values()),
            "extra": sum(slots.values()) - len(slots), "vmerge_src": vsrc}


def sketch_cells(table, got):
    """R1…R4 를 적용한 뒤의 칸. 글자 보존 대조용."""
    rows, width, _, _ = coords(table)
    full = {i for i, r in enumerate(rows)
            if len(r["cells"]) == 1 and r["cells"][0][0] == 0
            and r["cells"][0][1] == width and width > 0}
    out = []
    for i, row in enumerate(rows):
        if row["empty"]:
            continue                                   # R1 · 빈 행 제거
        if i in full:
            out.append([cell_text(row["cells"][0][2])])   # R1 · 문단
            continue
        out.append([cell_text(c) for (_, _, c) in row["cells"]])
    return out


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src)}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    by_path = {s.path: s.table for s in walk.tables(doc)}

    tables = []
    for label in labels.tables:
        if label.kind != "data":
            continue
        table = by_path.get(label.path)
        if table is None:
            continue
        info = analyze(table)
        info["path"] = label.path
        info["header_row"] = bool(stats.header_row(table))
        cur = current_cells(table)
        new = sketch_cells(table, info)
        info["cur_cells"] = sum(len(r) for r in cur)
        info["cur_chars"] = sum(len(c) for r in cur for c in r)
        info["new_cells"] = sum(len(r) for r in new)
        info["new_chars"] = sum(len(c) for r in new for c in r)
        src_t = collections.Counter(
            t for row in table.rows for c in row.cells
            for t in [cell_text(c).strip()] if t)
        new_t = collections.Counter(
            t for r in new for c in r for t in [c.strip()] if t)
        info["lost"] = sum((src_t - new_t).values())
        info["gained"] = sum((new_t - src_t).values())
        info["lost_text"] = sorted((src_t - new_t))[:3]
        info["gained_text"] = sorted((new_t - src_t))[:3]
        info["pic"] = picture_repeat(table)
        tables.append(info)
    got["tables"] = tables

    # 항목 8 — 본문 글자 중 표 안 글자 비율
    sites = walk.paragraphs(doc)
    body = sum(len(s.text) for s in sites)
    inside = sum(len(s.text) for s in sites if s.in_table)
    got["body_chars"] = body
    got["table_chars"] = inside

    # 항목 1 — 포장 (원문 XML)
    wrap = {"sdt_tr": 0, "sdt_tc": 0, "cx_tr": 0, "cx_tc": 0,
            "binding": 0, "xpath": []}
    with zipfile.ZipFile(src) as zf:
        name = next((n for n in zf.namelist()
                     if n.endswith("document.xml") and n.startswith("word/")),
                    None)
        if name:
            root = ET.fromstring(zf.read(name))
            parent = {c: p for p in root.iter() for c in p}
            for node in root.iter():
                if node.tag == W + "sdt":
                    pr = node.find(W + "sdtPr")
                    bind = (pr.find(W + "dataBinding")
                            if pr is not None else None)
                    if bind is not None:
                        wrap["binding"] += 1
                        wrap["xpath"].append(bind.get(W + "xpath", ""))
                if node.tag not in (W + "tr", W + "tc"):
                    continue
                kind = "tr" if node.tag == W + "tr" else "tc"
                up = parent.get(node)
                if up is not None and up.tag == W + "sdtContent":
                    wrap["sdt_" + kind] += 1
                elif up is not None and up.tag.endswith("}customXml"):
                    wrap["cx_" + kind] += 1
    got["wrap"] = wrap
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    # **`import` 로 들어올 때 돌지 않게 가둔다.** 가두지 않으면 이 파일을
    # 도우미로 `import` 하는 쪽(`table_stage1_sketch.py` ·
    # `table_stage2_probe.py`)에서 `main()` 이 남의 `sys.argv` 로 돌아
    # 엉뚱한 JSON 을 뱉는다. 측정값은 바뀌지 않는다.
    try:
        main()
    except BaseException as exc:              # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
