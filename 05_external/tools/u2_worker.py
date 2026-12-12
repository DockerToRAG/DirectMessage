# -*- coding: utf-8 -*-
"""U-2 — 두 규칙의 영향. **측정 전용. 구현하지 않는다.**

    python3 05_external/tools/u2_worker.py <문서>

## 흉내내는 규칙

    ① 표에서 풀려 나온 블록(퇴화 표의 칸, 꺼낸 가장자리 행)은 **선언된
       제목만** 제목이 되고 추론 판정은 하지 않는다
    ② 퇴화 표의 한 행은 **칸마다 블록이 하나뿐이면** `' | '` 로 이어 한 줄로
       낸다. 칸 안에 블록이 여럿이면 지금처럼 칸 순서대로 낸다

①을 둘로 쪼개 잰다. 판정에서 빼는 것과 선언을 출력에 내는 것은 **다른
사건**이고 뒤의 것이 `F-30` 이다.

    1a  추론 제외   `headings.is_candidate` 가 표 안 문단에서 거짓
    1b  F-30 수정   `_data_table` 이 꺼낸 행의 **선언** 제목을 `#` 으로 낸다

## 어디를 감싸는가 — 제품 코드를 고치지 않는다

    1a  dla.headings.is_candidate
    1b  emit._data_table            (원래 것을 부르지 않고 다시 쓴다)
    2   materialize._rowwise        퇴화 표에도 row_join 을 싣고 row_pipe 표시
        emit._group                 row 묶음에서 row_pipe 를 읽어 ' | ' 로 잇는다

`row_join` 은 지금 `key_value` 에만 실린다 (`materialize.py:417`). ②는 그
표시를 퇴화 표로 넓히는 것과 같다. 구분자를 전역으로 바꾸면 `key_value` 의
`문서번호 : 값` 이 함께 깨지므로 `row_pipe` 표시를 따로 둔다.
"""
from __future__ import annotations

import dataclasses
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))

from word2md import emit, materialize, parse                # noqa: E402
import word2md.__main__ as _cli                             # noqa: E402
from word2md.dla import headings as _headings               # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402

# **Q-90c 부터 이 계측은 눈이 먼다 — 멈춘다.** 제품이 표 · 행 묶음을
# ℓ(`lower._table` · `lower._row`)에서 구조 노드로 내리고 `emit._group` ·
# `emit._data_table` 이 없어졌다. 바꿔 끼우면 아무도 부르지 않는 이름을 더할
# 뿐이라 흉내낸 규칙이 출력에 닿지 않으면서 오류를 내지 않는다. 새 자리를
# 가로채게 고치면 값을 다시 내야 하므로 고치지 않는다 (Q-90c 카드 §3-3)
try:
    from word2md import lower as _lower                     # noqa: E402
except ImportError:                                         # Q-90a 이전 제품
    _lower = None
if _lower is not None and hasattr(_lower, "_table"):
    raise SystemExit(
        "u2_worker 멈춤 — 표와 행 묶음이 `lower._table` · `lower._row` 에서 "
        "구조 노드로 내려가고 `emit._group` · `emit._data_table` 을 지나지 "
        "않는다 (Q-90c). 그 둘을 바꿔 끼워 규칙을 흉내내는 이 도구는 "
        "흉내가 출력에 닿지 않는다")

import re                                                   # noqa: E402

DEGEN = ("degenerate_row", "degenerate_col")
_CELL = re.compile(r"^\.r(\d+)c(\d+)")
JOINED = []            # ②가 한 줄로 이은 행 — (표, 행, 칸수, 줄)
FLAT = []              # 1b 가 `#` 으로 낸 꺼낸 행 — (표, 행, 계층, 글자)


def _attr(node, name):
    for key, value in node.attrs:
        if key == name:
            return value
    return ""


def patch_1a():
    """표 안 문단의 **추론** 제목을 끈다. `declared` 는 손대지 않는다."""
    plain = _headings.is_candidate

    def wrapped(site, stat):
        # 규칙 ①(D-72)이 제품에 들어갔으므로 이 흉내는 **이제 무효과**다.
        # 도구를 돌릴 수 있게만 남긴다
        if site.in_table:
            return False
        return plain(site, stat)
    _headings.is_candidate = wrapped
    return ("is_candidate", plain)


def patch_1b():
    """꺼낸 가장자리 행의 **선언** 제목을 `#` 으로 낸다 (F-30 수정)."""
    plain = emit._data_table

    def wrapped(group, pen):
        table = pen.tables.get(group.head)
        plan = emit._r1(pen.node.get(group.head))
        got = plain(group, pen)
        if table is None or not plan:
            return got
        cut = sorted(emit._marks(plan, "r1_cut"))
        # 꺼낸 행의 첫 칸 첫 문단이 제목 노드인가
        heads = {}
        for index in cut:
            row = table.rows[index]
            if not row.cells:
                continue
            paths = emit._cell_index(table, row.cells[0], group.head)
            node = pen.node.get(paths[0]) if paths else None
            if node is not None and node.tag == "heading":
                try:
                    level = max(1, min(6, int(node.detail or 1)))
                except ValueError:
                    level = 1
                heads[index] = level
        if not heads:
            return got
        # 꺼낸 행의 줄은 `|` 로 시작하지 않는다. 순서가 `cut` 과 같다
        order = [n for n, line in enumerate(got)
                 if not line.startswith("| ")]
        if len(order) != len(cut):
            return got                      # 짝이 안 맞으면 손대지 않는다
        out = list(got)
        for place, index in zip(order, cut):
            level = heads.get(index)
            if level is None:
                continue
            body = emit._unmark(out[place])
            out[place] = "%s %s" % ("#" * level, body)
            FLAT.append((group.head, index, level, body[:60]))
        return out
    emit._data_table = wrapped
    return ("_data_table", plain)


def patch_2():
    """퇴화 표의 행을 `' | '` 로 잇는다 — 칸마다 블록이 하나뿐일 때만."""
    plain_row = materialize._rowwise
    plain_group = emit._group

    def rowwise(nodes):
        out = []
        for node in plain_row(nodes):
            if node.tag == "table" and node.detail in DEGEN:
                node = dataclasses.replace(node, attrs=tuple(sorted(
                    node.attrs + (("row_join", "1"), ("row_pipe", "1")))))
            out.append(node)
        return out

    def group(node, pen, depth=0):
        """`row` 묶음을 **칸 단위로** 다시 묶어 판정한다.

        트리에 "칸" 묶음이 없다 — `cells[owner]` 에 `_nest` 결과가 평평하게
        쌓이므로 한 칸의 문단 둘이 **member 둘**로 보인다. 그대로 세면
        "칸마다 블록이 하나뿐" 을 **같은 칸의 문단 둘**로 오인한다 (실측
        `331965935cf7 body[1] r0` — `r0c0` 의 문단 2개를 칸 2개로 셌다).
        그래서 경로의 `cM` 로 칸을 다시 잡는다.
        """
        if node.kind != "row":
            return plain_group(node, pen, depth)
        owner = node.head.rsplit(".r", 1)[0]
        table = pen.node.get(owner)
        if table is None or not _attr(table, "row_pipe"):
            return plain_group(node, pen, depth)
        # **기본 인자로 한 번만 렌더한다.** 지금의 비-data 가지가
        # `_paragraph(item, pen)` 를 부르므로 그래야 안 이을 때 바이트가
        # 같다. `key_value` 가 쓰는 `mark=False` 를 따르면 쪽 표식이 사라져
        # 출력이 공짜로 달라진다 (실측으로 겪었다)
        order, bag, flat, marks = [], {}, [], []
        for item in node.members:
            path = item.head if hasattr(item, "members") else item.path
            found = _CELL.match(path[len(owner):])
            key = found.group(2) if found else "?"
            got = (plain_group(item, pen, depth) if hasattr(item, "members")
                   else emit._paragraph(item, pen))
            flat.extend(got)
            if key not in bag:
                order.append(key)
                bag[key] = []
            for line in got:
                if not line.strip():
                    continue
                (marks if line.startswith("[Page_") else bag[key]).append(line)
        pieces = [bag[key] for key in order]
        if "?" in bag or len(pieces) < 2 or any(len(x) != 1 for x in pieces):
            return flat                                  # 칸 순서대로
        line = " | ".join(one[0] for one in pieces)
        JOINED.append((owner, node.head.rsplit(".r", 1)[1],
                       len(pieces), line[:90]))
        return marks + ([line] if line.strip() else [])

    materialize._rowwise = rowwise
    emit._group = group
    return ("rowwise+group", (plain_row, plain_group))


def restore(saved):
    for name, plain in saved:
        if name == "is_candidate":
            _headings.is_candidate = plain
        elif name == "_data_table":
            emit._data_table = plain
        elif name == "rowwise+group":
            materialize._rowwise, emit._group = plain


def render(src, modes):
    del JOINED[:]
    del FLAT[:]
    saved = []
    if "1a" in modes:
        saved.append(patch_1a())
    if "1b" in modes:
        saved.append(patch_1b())
    if "2" in modes:
        saved.append(patch_2())
    try:
        doc = parse.parse(src)
        labels = pipeline.run(doc)
        result = materialize.apply(labels.refined, labels.tables,
                                   walk.tables(doc), pages=labels.pages1)
        out = emit.render(doc, labels, result)
    finally:
        restore(saved)
    return out.markdown, labels, list(JOINED), list(FLAT)


def heads_of(labels, kinds, sites):
    """제목 라벨을 (경로, 계층, 출처, 근거, 글자, 소유 표) 로."""
    owner = {}
    for label in labels.tables:
        owner[label.path] = label.kind
    got = []
    for head in labels.headings:
        table = ""
        for path in owner:
            if head.path.startswith(path + "."):
                if len(path) > len(table):
                    table = path
        got.append({"path": head.path, "level": head.level,
                    "source": head.source, "evidence": head.evidence,
                    "text": head.text[:100], "table": table,
                    "d1": owner.get(table, "")})
    return got


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    sites = None
    base, labels0, _, _ = render(src, ())
    got["base_heads"] = heads_of(labels0, None, sites)
    for name, modes in (("1a", ("1a",)), ("1b", ("1b",)),
                        ("2", ("2",)), ("all", ("1a", "1b", "2"))):
        text, labels, joined, flat = render(src, modes)
        got[name] = {
            "same": text == base,
            "heads": heads_of(labels, None, sites) if name in ("1a", "all")
            else None,
            "joined": joined,
            "flat": flat,
            "lines_before": len(base.splitlines()),
            "lines_after": len(text.splitlines()),
        }
    got["tables"] = {label.path: {"d1": label.kind, "canon": label.canon,
                                  "rows": label.rows}
                     for label in labels0.tables}
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
