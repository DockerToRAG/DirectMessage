# -*- coding: utf-8 -*-
"""U-1 — 풀린 표에서 나온 블록의 **출력 실태**. 측정 전용. 일꾼이다.

## 어떻게 "그 블록의 출력" 을 집는가

`emit` 은 줄 목록을 돌려주지 Nothing 노드별 대응을 주지 않는다. 그래서
`emit._group` 과 `emit._paragraph` 를 **감싸 기록한다** — 둘 다 모듈 전역으로
서로를 부르므로 재귀 호출도 감싼 쪽을 지난다. 문서 전체를 **한 번만** 정상
순서로 돌리므로 `_Pen` 의 상태(쪽 표식·각주)가 실제 출력과 같다.

**제품 코드를 고치지 않는다.** 이 파일 안에서만 감싸고 끝에 되돌린다.

## 길 (`lane`) — 같은 글자가 어느 경로로 나왔는가

    퇴화칸    D1 이 degenerate_row·degenerate_col 인 표의 칸
    격자칸    D1 이 grid 인 표의 칸
    키값칸    D1 이 key_value 인 표의 칸
    가장자리  `data` 표에서 R1 이 문단으로 꺼낸 전폭 행(`r1_cut`)의 칸
    유지전폭  `data` 표에서 표 안에 남긴 사이의 전폭 행(`r1_keep`)
    표칸      그 밖의 `data` 표 칸 (GFM 표로 나간다)
    본문      표 밖

## 세는 갈래 — **불린이다** (AGENTS.md §6.6)

`emitted` 는 출력 여부를 참·거짓으로만 적는다. 0번과 '1번 이상'은 갈리지만
**1번과 2번 이상은 갈리지 않는다** — 되풀이는 이 기록에 남지 않는다.
"""
from __future__ import annotations

import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                        # noqa: E402
from word2md import emit, ir0, materialize, parse          # noqa: E402
from word2md.dla import pipeline, walk                     # noqa: E402

# **Q-90b 부터 이 계측은 눈이 먼다 — 멈춘다.** 제품이 표 밖 문단과 목록
# 항목을 ℓ(`lower.paragraph`)에서 직접 내리고 `emit._paragraph` 를 지나지
# 않는다. 감싸 두면 일부만 보면서 오류를 내지 않는다. 새 자리를 가로채게
# 고치면 값을 다시 내야 하므로 고치지 않는다 (Q-90b 카드 §3-2)
try:
    from word2md import lower as _lower                     # noqa: E402
except ImportError:                                         # Q-90a 이전 제품
    _lower = None
if _lower is not None and hasattr(_lower, "paragraph"):
    raise SystemExit(
        "unwrap_worker 멈춤 — 표 밖 문단(`본문` 길)과 목록 항목이 "
        "`lower.paragraph` 에서 바로 내려가 `emit._paragraph` 를 지나지 "
        "않는다 (Q-90b). 그 입구의 기록으로 출력 여부를 적는 이 도구는 그 "
        "문단을 '안 나갔다' 로 적는다")

CELL = re.compile(r"^(.*?)\.r(\d+)c(\d+)\[")
LANE = {"degenerate_row": "퇴화칸", "degenerate_col": "퇴화칸",
        "grid": "격자칸", "key_value": "키값칸"}
BOLD = re.compile(r"^\*\*(.+)\*\*$")
HEAD = re.compile(r"^(#+) ")


def record(out_group, out_para, out_data):
    """`emit` 의 세 함수를 감싼다. `(원래, 감싼 것)` 둘을 돌려준다.

    `_data_table` 까지 감싸는 이유 — R1 이 꺼낸 전폭 행은 `_paragraph` 를
    **지나지 않는다.** `_data_table` 이 `_cell_text` 로 글자를 만들어
    `out.append(got.strip())` 하므로 평문 한 줄이다. 그래서 그 줄을 집으려면
    `_data_table` 의 돌려준 값을 봐야 한다. 그 안에서 `|` 로 시작하지 않는
    항목이 **꺼낸 행의 줄**이고 문서 순서를 지킨다.
    """
    plain_group, plain_para = emit._group, emit._paragraph
    plain_data = emit._data_table

    def data(group, pen):
        got = plain_data(group, pen)
        out_data[group.head] = list(got)
        return got

    def group(node, pen, depth=0):
        got = plain_group(node, pen, depth)
        out_group.append({"kind": node.kind, "head": node.head,
                          "detail": node.detail, "out": list(got)})
        return got

    def para(node, pen, indent="", lead=True, mark=True):
        got = plain_para(node, pen, indent, lead, mark)
        out_para.setdefault(node.path, []).extend(got)
        return got

    return ((plain_group, plain_para, plain_data), (group, para, data))


def shape(lines):
    """꺼낸 칸들의 출력 모양. 줄 수와 꼴만 본다."""
    body = [x for x in lines if x.strip() and not x.startswith("[Page_")]
    if not body:
        return "빈 출력"
    if len(body) == 1:
        return "한 줄로 이어짐"
    return "칸마다 문단"


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sites = {s.path: s.table for s in walk.tables(doc)}
    result = materialize.apply(labels.refined, labels.tables,
                               walk.tables(doc), pages=labels.pages1)

    groups, paras, datas = [], {}, {}
    plain, wrapped = record(groups, paras, datas)
    emit._group, emit._paragraph, emit._data_table = wrapped
    try:
        emit.render(doc, labels, result)
    finally:
        emit._group, emit._paragraph, emit._data_table = plain

    heads = {h.path: h for h in labels.headings}
    plan, lane, kind, canon = {}, {}, {}, {}
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        kind[label.path] = label.kind
        canon[label.path] = label.canon
        if label.kind == "data":
            edge = set(label.edge or ())
            full = set(label.full or ())
            if edge or full:
                plan[label.path] = materialize._plan(table, edge, full)

    def marks(path, key):
        raw = plan.get(path, {}).get(key, "")
        return {int(x) for x in raw.split(",") if x}

    def cut_map(path):
        """꺼낸 행 → 그 행이 낸 줄. **길이가 맞을 때만** 짝지운다.

        `_data_table` 은 `got.strip()` 이 비면 넣지 않으므로 길이가 어긋날
        수 있다. 어긋나면 짝짓지 않고 `None` 을 두어 **추측하지 않는다**.
        """
        rows = sorted(marks(path, "r1_cut"))
        lines = [x for x in datas.get(path, []) if not x.startswith("| ")]
        if len(rows) != len(lines):
            return None
        return {str(r): line for r, line in zip(rows, lines)}

    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        shaped = _canon.analyze(table)
        block = next((g for g in groups
                      if g["head"] == label.path and g["kind"] == "table"),
                     None)
        got["tables"].append({
            "path": label.path, "d1": label.kind, "canon": label.canon,
            "rows": len(table.rows),
            "cells": [len(row.cells) for row in table.rows],
            "logical": label.logical,
            "edge": list(label.edge), "full": list(label.full),
            "body": [n for n, r in enumerate(label.roles) if r == "body"],
            "cut": sorted(marks(label.path, "r1_cut")),
            "drop": sorted(marks(label.path, "r1_drop")),
            "keep": sorted(marks(label.path, "r1_keep")),
            "grid": ["".join(line) for line in shaped.grid],
            "out": block["out"] if block else None,
            "data_out": datas.get(label.path),
            "cut_lines": [x for x in datas.get(label.path, [])
                          if not x.startswith("| ")],
            "cut_map": cut_map(label.path),
            "bad": list(shaped.note[:2]),
        })

    got["paras"] = []
    for site in walk.paragraphs(doc):
        path, para = site.path, site.para
        text = para.text.strip()
        if not text:
            continue
        hit = CELL.match(path)
        owner = hit.group(1) if hit else ""
        row = int(hit.group(2)) if hit else -1
        col = int(hit.group(3)) if hit else -1
        if not hit or owner not in kind:
            where = "본문"
        elif kind[owner] in LANE:
            where = LANE[kind[owner]]
        elif row in marks(owner, "r1_cut"):
            where = "가장자리"
        elif row in marks(owner, "r1_keep"):
            where = "유지전폭"
        else:
            where = "표칸"
        head = heads.get(path)
        out = paras.get(path, [])
        if where in ("가장자리",):
            got_map = cut_map(owner) or {}
            line = got_map.get(str(row))
            out = [line] if line is not None else []
        plainish = [x for x in out if x.strip()
                    and not x.startswith("[Page_")]
        level = 0
        for line in plainish:
            got_head = HEAD.match(line)
            if got_head:
                level = len(got_head.group(1))
                break
        got["paras"].append({
            "path": path, "lane": where, "table": owner,
            "row": row, "col": col, "text": text[:120],
            "len": len(text),
            "d1": kind.get(owner, ""), "canon": canon.get(owner, ""),
            "head": bool(head), "level": head.level if head else level,
            "source": head.source if head else "",
            "evidence": head.evidence if head else "",
            "bold": bool(plainish and BOLD.match(plainish[0])),
            "out": plainish[:2],
            "emitted": bool(plainish),
        })
    got["median_len"] = (labels.stats.median_len
                         if labels.stats is not None else None)
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
