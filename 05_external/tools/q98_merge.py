# -*- coding: utf-8 -*-
"""Q-98 ① — **병합 반복을 결정으로 다시 가른다** (D-123 · D-136 · D-141).

측정 전용이다. 제품을 바꾸지 않고, 끝값은 언제나 0 이다 — 판정하지 않는다.

## 묻는 것

④ 의 열린 항목 둘 — **Q-44**(`7eddd8e4…` 전폭이 아닌 행의 글자가 논리 열
여럿에)와 **F-53**(`a93b5d62… body[15].r45c1`·`r47c1`) — 이 **원점 하나의
반복**인가. 그리고 결정과 갈릴 수 있는 자리를 센다.

    ㉠ 세 갈래 — 원점 칸이 표 칸으로 0번 · 1번 · 2번 이상 (AGENTS §6.6)
    ㉡ 같은 행에서 원점이 다른데 찍힌 글자가 같은 칸 (결함 후보)
    ㉢ 표 안 전폭 행이 글자를 2번 이상 내는가 (D-141 위반)
    ㉣ `vMerge` 이어짐 칸이 제 글자를 가진 자리 (Q-98 멈춤 조건)
    ㉤ 그림 칸 아래 이어짐 (D-39 예외) · 옛 `hMerge` 이어짐
    ㉥ 같은 원점의 반복인데 찍힌 글자가 다른 칸 (굵게 갈림 — 결정에 없다)

## 어떻게 재는가 — 제품이 놓은 칸을 그대로 받는다

ℓ 이 GFM 표 하나를 내는 자리(`lower._segment`)와 그 안에서 칸을 놓는
`grid.layout` 을 감싸 **제품이 칸 자리마다 놓은 IR₀ 칸**과 **찍힌 IR₂ 칸**을
함께 받는다. 원점이 하나인지는 **놓인 IR₀ 칸의 정체**(`(행, 칸 번호)`)로
가린다 — 글자가 같은지로 가리지 않는다.

같은 자리를 **이 도구가 따로 유도한 원점**과 견준다 (`_independent`). 유도는
IR₀ 선언(`gridBefore` · `gridSpan` · `vMerge`)만 읽고 제품 함수를 부르지
않는다. 둘이 갈리는 자리는 갈래로 센다 — 그림 아래 비움(D-39)은 예상한
갈림이다.

**감싸는 자리가 Q-98 ① 기준 커밋(`f0a2f72`)의 ℓ 이다.** Q-98 ② 뒤로 ℓ 은
`grid.layout` 을 부르지 않고 M 이 실은 병합 원형을 읽는다 — 이 도구는 그
제품에 맞지 않는다. 같은 세 갈래를 그 뒤로는 `04_check/emitted.py` 의 표 칸
셈이 `Cell.src`(원점 칸 경로)로 낸다.

## 단위

    자리        GFM 표 칸 하나 (조각 하나의 행 × 논리 열)
    원점 칸      조각이 내는 행의 IR₀ 칸 가운데 **내용이 있는 것** — 칸의
                직속 문단에 글자가 있거나 내보낼 그림 · 차트가 있다
                (`target` 이 빈 도형은 미디어가 아니다 · `lower._pictures`).
                중첩 표만 든 칸은 뺀다 (M4 가 표 뒤로 꺼낸다 · D-126)
    출력 횟수    그 원점 칸이 놓인 자리 가운데 **찍힌 IR₂ 칸이 비지 않은**
                자리의 수

빈 머리 행(D-92)은 IR₀ 행이 아니므로 자리에서 뺀다.

    python3 05_external/tools/q98_merge.py --src <사본>/03_src \\
        --src-id <03_src 묶음 해시> --paths <목록> --out <결과.md>

경로는 **목록 파일에서 한 줄씩** 읽는다 — 공백이 든 파일명이 있다.
"""

from __future__ import annotations

import argparse
import collections
import io
import os
import re
import sys
import unicodedata

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))


def _pinned(argv):
    """`--src <경로>` 를 **import 보다 먼저** 읽는다 (Q-46 · Q-64 의 함정)."""
    for index, item in enumerate(argv):
        if item == "--src" and index + 1 < len(argv):
            return argv[index + 1]
        if item.startswith("--src="):
            return item.split("=", 1)[1]
    return ""


SRC = _pinned(sys.argv) or os.path.join(ROOT, "03_src")
sys.path.insert(0, SRC)

from word2md import canon, emit, grid, ir0, lower, parse  # noqa: E402
from word2md.__main__ import convert                     # noqa: E402
from word2md.dla import walk                             # noqa: E402

# Q-44 · F-53 의 자리 — `(이름, 문서 이름 머리, 표 경로, IR₀ 행)`. `F-53 곁`
# 은 같은 표에서 번호 목록 칸(`1.`~`4.`)이 한 행에 둘 나가는 지금의 자리다
TARGETS = (
    ("Q-44", "7eddd8e4", "body[0]", 2),
    ("F-53", "a93b5d62", "body[15]", 45),
    ("F-53", "a93b5d62", "body[15]", 47),
    ("F-53 곁", "a93b5d62", "body[15]", 22),
    ("F-53 곁", "a93b5d62", "body[15]", 24),
)

# ── 제품이 놓은 칸을 받는다 ──────────────────────────────────────────────

_SHAPES = []
_SEGS = []
_REAL_LAYOUT = grid.layout
_REAL_SEGMENT = lower._segment


def _layout_spy(table, rows=None):
    shape = _REAL_LAYOUT(table, rows)
    _SHAPES.append(shape)
    return shape


def _segment_spy(table, rows, head, once, pen, owner, head_src=""):
    _SHAPES.clear()
    made = _REAL_SEGMENT(table, rows, head, once, pen, owner, head_src)
    if made:
        _SEGS.append(dict(table=table, order=list(head) + list(rows),
                          once=set(once), owner=owner, shape=_SHAPES[0],
                          made=made[0]))
    return made


grid.layout = _layout_spy
lower._segment = _segment_spy


# ── IR₀ 를 읽는 작은 함수 ────────────────────────────────────────────────


def _paras(cell):
    return [b for b in cell.blocks if isinstance(b, ir0.Paragraph)]


def _text(cell) -> str:
    return " ".join(" ".join(p.text for p in _paras(cell)).split())


def _picture(cell) -> bool:
    """그림 · 차트가 있는가 — **도형도 센다** (`grid` 의 그림 예외와 같은 눈)."""
    return any(isinstance(item, (ir0.Drawing, ir0.Chart))
               for para in _paras(cell) for item in para.inlines)


def _media(cell) -> bool:
    """내보낼 그림 · 차트가 있는가 — `target` 이 빈 `Drawing`(선 · 화살표 같은
    도형)은 미디어가 아니다 (`lower._pictures` 와 같은 눈)."""
    return any(isinstance(item, ir0.Chart)
               or (isinstance(item, ir0.Drawing) and item.target)
               for para in _paras(cell) for item in para.inlines)


def _nested(cell) -> bool:
    return any(isinstance(block, ir0.Table) for block in cell.blocks)


def _content(cell) -> bool:
    return bool(_text(cell)) or _media(cell)


def _before(row) -> int:
    prop = row.props.get("trPr/gridBefore")
    try:
        return max(int(prop.val or "0"), 0) if prop is not None else 0
    except (TypeError, ValueError):
        return 0


def _h_merge(cell) -> str:
    prop = cell.props.get("tcPr/hMerge")
    if prop is None:
        return ""
    return prop.val or "continue"


def _independent(table, order):
    """자리마다 원점 `(행, 칸 번호)` — **이 도구의 유도**다. 그림 예외는 없다.

    논리 열은 조각의 행이 실제로 쓴 격자 경계다 (D-39). 이어짐 칸
    (`vMerge=continue`)은 조각 안 바로 위 행의 같은 자리를 잇고, 조각 첫
    행의 이어짐 칸은 위가 없으므로 자기 자신이다.
    """
    marks = set()
    for r in order:
        cursor = _before(table.rows[r])
        for cell in table.rows[r].cells:
            wide = max(cell.grid_span, 1)
            marks.update((cursor, cursor + wide))
            cursor += wide
    marks = sorted(marks)
    at = {mark: k for k, mark in enumerate(marks)}
    width = max(0, len(marks) - 1)
    out = []
    for i, r in enumerate(order):
        line = [None] * width
        cursor = _before(table.rows[r])
        for c, cell in enumerate(table.rows[r].cells):
            wide = max(cell.grid_span, 1)
            for j in range(at[cursor], at[cursor + wide]):
                if cell.v_merge == "continue" and i > 0:
                    line[j] = out[i - 1][j]
                else:
                    line[j] = (r, c)
            cursor += wide
        out.append(line)
    return out


def _render(cell) -> str:
    """IR₂ 칸을 E 가 찍는 글자 그대로."""
    return emit._inlines(cell.inlines, True)


def _plain(text: str) -> str:
    return text.replace("**", "")


# ── 문서 하나 ────────────────────────────────────────────────────────────


def measure(path, tally, notes):
    """문서 하나를 재어 `tally` 와 `notes` 에 더한다."""
    name = unicodedata.normalize("NFC", os.path.basename(path))
    _SEGS.clear()
    try:
        convert(path)
    except Exception as exc:                            # noqa: BLE001
        tally["문서 · 변환 실패"] += 1
        notes["failed"].append("%s %s" % (name, type(exc).__name__))
        return
    tally["문서 · 읽힘"] += 1
    doc_short = name[:12]
    doc = parse.parse(path)
    _census(doc, doc_short, tally, notes)
    for seg in _SEGS:
        _segment(seg, doc_short, tally, notes)


def _census(doc, short, tally, notes):
    """본문 표 전부(중첩 · `sdt` 안 포함)의 `vMerge` 이어짐 · `hMerge`."""
    for site in walk.tables(doc):
        for r, row in enumerate(site.table.rows):
            for c, cell in enumerate(row.cells):
                if _h_merge(cell):
                    tally["hMerge 선언 칸"] += 1
                    if _h_merge(cell) == "continue":
                        tally["hMerge 이어짐 칸"] += 1
                        notes["hmerge_docs"].add(short)
                if cell.v_merge != "continue":
                    continue
                tally["vMerge 이어짐 칸"] += 1
                notes["vcont_docs"].add(short)
                if r == 0:
                    tally["vMerge 이어짐 칸 · 표 첫 행"] += 1
                if _text(cell):
                    tally["vMerge 이어짐 칸 · 제 글자"] += 1
                    notes["vcont_text_docs"].add(short)
                    notes["vcont_text"].append(
                        "%s %s.r%dc%d %r" % (short, site.path, r, c,
                                              _text(cell)[:40]))
                if _picture(cell):
                    tally["vMerge 이어짐 칸 · 제 그림"] += 1
                    notes["vcont_pic"].append("%s %s.r%dc%d"
                                              % (short, site.path, r, c))
                if _nested(cell):
                    tally["vMerge 이어짐 칸 · 제 중첩 표"] += 1
                    notes["vcont_nested"].append("%s %s.r%dc%d"
                                                 % (short, site.path, r, c))


def _segment(seg, short, tally, notes):
    """GFM 표 하나(조각 하나)의 자리를 센다."""
    table, order, once = seg["table"], seg["order"], seg["once"]
    owner, shape, made = seg["owner"], seg["shape"], seg["made"]
    rows2 = [made.head] + list(made.rows)
    if len(rows2) == len(order) + 1:
        rows2 = rows2[1:]                      # 빈 머리 행 (D-92)
        tally["표 · 빈 머리 행"] += 1
    if len(rows2) != len(order):
        notes["broken"].append("%s %s 행 수 %d ≠ %d"
                               % (short, owner, len(rows2), len(order)))
        return
    tally["표 · GFM 조각"] += 1
    notes["table_docs"].add(short)
    where = {}
    for r, row in enumerate(table.rows):
        for c, cell in enumerate(row.cells):
            where[id(cell)] = (r, c)
    mine = _independent(table, order)
    mark, origin, width, _note, cells = canon.build_cells(table)
    full = {r for r in order
            if canon.is_full(mark[r], origin[r], width)}

    # 자리 → 놓인 원점 · 찍힌 글자
    seats = collections.defaultdict(list)          # 원점 → [(i, j, 찍힘)]
    for i, r in enumerate(order):
        line = shape[i]
        printed = []
        for j, cell in enumerate(line):
            tally["자리"] += 1
            got = where.get(id(cell)) if cell is not None else None
            ind = mine[i][j] if j < len(mine[i]) else None
            text = _render(rows2[i].cells[j]) if j < len(
                rows2[i].cells) else ""
            if got is None:
                if ind is not None:
                    above = table.rows[ind[0]].cells[ind[1]]
                    if ind[0] != r and _picture(above):
                        tally["자리 · 그림 아래 비움 (D-39)"] += 1
                        notes["pic_units"].add((short, owner, ind))
                        notes["pic_docs"].add(short)
                    else:
                        tally["자리 · 제품 빈 자리 ≠ 유도"] += 1
                        notes["mismatch"].append("%s %s r%d j%d 유도 %s"
                                                 % (short, owner, r, j, ind))
                else:
                    tally["자리 · 덮는 칸 없음"] += 1
                continue
            if got != ind:
                tally["자리 · 놓인 칸 ≠ 유도"] += 1
                notes["mismatch"].append("%s %s r%d j%d 제품 %s 유도 %s"
                                         % (short, owner, r, j, got, ind))
            cell0 = table.rows[got[0]].cells[got[1]]
            if got[0] != r:
                tally["자리 · 세로 반복 (위 행의 원점)"] += 1
            elif cell0.v_merge == "continue":
                tally["자리 · 이어짐 칸이 제자리 (조각 첫 행)"] += 1
            elif sum(1 for x in line if x is cell) >= 2:
                tally["자리 · 가로 반복 (같은 행의 원점)"] += 1
            else:
                tally["자리 · 제 칸 하나"] += 1
            seats[got].append((i, j, text))
            if text:
                printed.append((text, got))
        # ㉡ 같은 행 · 원점 다름 · 글자 같음
        by_text = collections.defaultdict(list)
        for text, got in printed:
            if got not in by_text[text]:
                by_text[text].append(got)
        for text in sorted(by_text):
            if len(by_text[text]) >= 2:
                tally["㉡ 원점 다름 · 글자 같음 — 묶음"] += 1
                tally["㉡ 원점 다름 · 글자 같음 — 칸"] += len(
                    [1 for t, _ in printed if t == text])
                notes["same_text_docs"].add(short)
                notes["same_text_rows"].add((short, owner, r))
                # 원문(IR₀ 칸의 글자)도 같은가 — 다르면 제품이 같게 만든 것이다
                raw = {_text(table.rows[a].cells[b]) for a, b in
                       by_text[text]}
                if len(raw) == 1:
                    tally["㉡ · 원문 글자도 같다"] += 1
                else:
                    tally["㉡ · 원문 글자는 다르다"] += 1
                    notes["same_text_diff"].append(
                        "%s %s r%d 원점 %s %r 원문 %s"
                        % (short, owner, r, by_text[text], text[:40],
                           sorted(x[:30] for x in raw)))
                if len(notes["same_text"]) < 12:
                    notes["same_text"].append(
                        "%s %s r%d 원점 %s %r"
                        % (short, owner, r, by_text[text], text[:40]))
        # ㉢ 표 안 전폭 행
        if r in full:
            tally["㉢ 표 안 전폭 행"] += 1
            many = len(printed)
            if r in once:
                tally["㉢ 표 안 전폭 행 · r1_keep"] += 1
            if many >= 2:
                tally["㉢ 표 안 전폭 행 · 2번 이상"] += 1
                notes["full_twice"].append("%s %s r%d %d번 %r"
                                           % (short, owner, r, many,
                                              printed[0][0][:40]))
            elif many == 1:
                tally["㉢ 표 안 전폭 행 · 1번"] += 1
            else:
                tally["㉢ 표 안 전폭 행 · 0번 (빈 행)"] += 1

    # ㉠ 세 갈래 — 조각이 내는 행의 내용 있는 IR₀ 칸
    for i, r in enumerate(order):
        for c, cell in enumerate(table.rows[r].cells):
            if not _content(cell):
                if _nested(cell):
                    tally["원점 칸 밖 · 중첩 표만"] += 1
                elif _picture(cell):
                    tally["원점 칸 밖 · 미디어 없는 도형만"] += 1
                continue
            key = (r, c)
            hits = [(a, b) for a, b, text in seats.get(key, []) if text]
            rows_hit = {a for a, _ in hits}
            tally["㉠ 원점 칸"] += 1
            if not hits:
                tally["㉠ 0번"] += 1
                notes["zero_docs"].add(short)
                notes["zero"].append("%s %s.r%dc%d v_merge=%r %r"
                                     % (short, owner, r, c, cell.v_merge,
                                        _text(cell)[:40]))
                continue
            if len(hits) == 1:
                tally["㉠ 1번"] += 1
                if len(seats.get(key, [])) >= 2:
                    tally["㉠ 1번 · 덮는 자리 둘 이상"] += 1
                continue
            tally["㉠ 2번 이상"] += 1
            notes["many_docs"].add(short)
            wide = any(sum(1 for a, _ in hits if a == row) >= 2
                       for row in rows_hit)
            tall = len(rows_hit) >= 2
            tally["㉠ 2번 이상 · %s" % ("가로 + 세로" if wide and tall
                                       else "가로만" if wide
                                       else "세로만")] += 1
            texts = [text for _, _, text in seats[key] if text]
            if len(set(texts)) >= 2:
                tally["㉥ 같은 원점 · 찍힌 글자 다름"] += 1
                notes["bold_docs"].add(short)
                if len({_plain(t) for t in texts}) == 1:
                    tally["㉥ 같은 원점 · 굵게만 다름"] += 1
                if len(notes["bold"]) < 6:
                    notes["bold"].append("%s %s.r%dc%d %s"
                                         % (short, owner, r, c,
                                            " / ".join(texts)[:120]))

    # Q-44 · F-53
    for label, head, table_path, row in TARGETS:
        if not short.startswith(head) or owner != table_path:
            continue
        if row not in order:
            continue
        i = order.index(row)
        notes["targets"].append("%s · %s %s r%d — 조각 행 %d–%d · 논리 열 %d"
                                % (label, short, owner, row, order[0],
                                   order[-1], len(shape[i])))
        cursor = _before(table.rows[row])
        for c, cell in enumerate(table.rows[row].cells):
            wide = max(cell.grid_span, 1)
            notes["targets"].append(
                "    IR₀ c%d 격자 %d–%d vMerge=%r %r"
                % (c, cursor, cursor + wide - 1, cell.v_merge,
                   _text(cell)[:30]))
            cursor += wide
        for j, cell in enumerate(shape[i]):
            got = where.get(id(cell)) if cell is not None else None
            notes["targets"].append(
                "    자리 %d ← 원점 %s · 유도 %s · %r"
                % (j, "r%dc%d" % got if got else "-",
                   "r%dc%d" % mine[i][j] if mine[i][j] else "-",
                   _render(rows2[i].cells[j])[:60]))


# ── 결과 ─────────────────────────────────────────────────────────────────


def read_paths(name):
    out = []
    for line in io.open(name, encoding="utf-8"):
        line = line.rstrip("\n")
        if line.strip():
            out.append(line)
    return out


def report(args, tally, notes, total) -> str:
    w = []
    w.append("# Q-98 ① — 병합 반복 재분류 (측정 전용 · 제품 불변)")
    w.append("")
    w.append("| | |")
    w.append("|---|---|")
    w.append("| 기준 커밋 | `%s` |" % args.commit)
    w.append("| `03_src` 묶음 해시 | `%s` |" % args.src_id)
    w.append("| 목록 | `%s` (%d경로) |" % (args.paths, total))
    w.append("| 도구 | `05_external/tools/q98_merge.py` |")
    w.append("| 문서 | 읽힘 %d · 변환 실패 %d |"
             % (tally["문서 · 읽힘"], tally["문서 · 변환 실패"]))
    w.append("")

    def table(title, keys, docs=None):
        w.append("## " + title)
        w.append("")
        w.append("| 갈래 | 수 |")
        w.append("|---|---:|")
        for key in keys:
            w.append("| %s | %d |" % (key, tally[key]))
        if docs:
            for label, bag in docs:
                w.append("| %s | %d |" % (label, len(notes[bag])))
        w.append("")

    table("GFM 표와 자리", [
        "표 · GFM 조각", "표 · 빈 머리 행", "자리",
        "자리 · 제 칸 하나", "자리 · 가로 반복 (같은 행의 원점)",
        "자리 · 세로 반복 (위 행의 원점)",
        "자리 · 이어짐 칸이 제자리 (조각 첫 행)",
        "자리 · 그림 아래 비움 (D-39)", "자리 · 덮는 칸 없음",
        "자리 · 놓인 칸 ≠ 유도", "자리 · 제품 빈 자리 ≠ 유도"],
        [("GFM 표가 있는 문서", "table_docs")])
    table("㉠ 세 갈래 — 원점 칸의 출력 횟수 (AGENTS §6.6)", [
        "㉠ 원점 칸", "㉠ 0번", "㉠ 1번", "㉠ 1번 · 덮는 자리 둘 이상",
        "㉠ 2번 이상", "㉠ 2번 이상 · 가로만", "㉠ 2번 이상 · 세로만",
        "㉠ 2번 이상 · 가로 + 세로", "원점 칸 밖 · 중첩 표만",
        "원점 칸 밖 · 미디어 없는 도형만"],
        [("0번이 있는 문서", "zero_docs"), ("2번 이상이 있는 문서",
                                         "many_docs")])
    table("㉡ 같은 행 · 원점이 다른데 찍힌 글자가 같다 (결함 후보)", [
        "㉡ 원점 다름 · 글자 같음 — 묶음", "㉡ 원점 다름 · 글자 같음 — 칸",
        "㉡ · 원문 글자도 같다", "㉡ · 원문 글자는 다르다"],
        [("행", "same_text_rows"), ("문서", "same_text_docs")])
    table("㉢ 표 안 전폭 행 (D-141 — 글자 한 번)", [
        "㉢ 표 안 전폭 행", "㉢ 표 안 전폭 행 · r1_keep",
        "㉢ 표 안 전폭 행 · 0번 (빈 행)", "㉢ 표 안 전폭 행 · 1번",
        "㉢ 표 안 전폭 행 · 2번 이상"])
    table("㉣ `vMerge` 이어짐 칸 — 본문 표 전부 (중첩 · `sdt` 안 포함)", [
        "vMerge 이어짐 칸", "vMerge 이어짐 칸 · 표 첫 행",
        "vMerge 이어짐 칸 · 제 글자", "vMerge 이어짐 칸 · 제 그림",
        "vMerge 이어짐 칸 · 제 중첩 표"],
        [("이어짐 칸이 있는 문서", "vcont_docs"),
         ("제 글자가 있는 문서", "vcont_text_docs")])
    table("㉤ 그림 칸 아래 · 옛 `hMerge`", [
        "자리 · 그림 아래 비움 (D-39)", "hMerge 선언 칸",
        "hMerge 이어짐 칸"],
        [("그림 원점 (자리 묶음)", "pic_units"), ("그림 아래 비움 문서",
                                              "pic_docs"),
         ("hMerge 이어짐 문서", "hmerge_docs")])
    table("㉥ 같은 원점 · 찍힌 글자가 다르다 (결정에 없다 — 보고만)", [
        "㉥ 같은 원점 · 찍힌 글자 다름", "㉥ 같은 원점 · 굵게만 다름"],
        [("문서", "bold_docs")])

    w.append("## Q-44 · F-53 — 자리마다 놓인 원점")
    w.append("")
    w.append("```text")
    w.extend(notes["targets"] or ["(자리를 찾지 못했다)"])
    w.append("```")
    w.append("")
    for title, bag in (("㉠ 0번 (전부)", "zero"),
                       ("㉡ 예시 (앞 12)", "same_text"),
                       ("㉡ 원문 글자는 다르다 (전부)", "same_text_diff"),
                       ("㉢ 2번 이상 (전부)", "full_twice"),
                       ("㉣ 제 글자 (전부)", "vcont_text"),
                       ("㉣ 제 그림 (전부)", "vcont_pic"),
                       ("㉣ 제 중첩 표 (전부)", "vcont_nested"),
                       ("㉥ 예시 (앞 6)", "bold"),
                       ("자리 갈림 (전부)", "mismatch"),
                       ("행 수 어긋남 (전부)", "broken"),
                       ("변환 실패 (전부)", "failed")):
        w.append("### " + title)
        w.append("")
        w.append("```text")
        w.extend(notes[bag] or ["(없음)"])
        w.append("```")
        w.append("")
    pics = sorted(notes["pic_units"])
    w.append("### ㉤ 그림 원점 (전부)")
    w.append("")
    w.append("```text")
    w.extend("%s %s r%dc%d" % (a, b, c[0], c[1]) for a, b, c in pics)
    if not pics:
        w.append("(없음)")
    w.append("```")
    w.append("")
    return "\n".join(w)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="")
    ap.add_argument("--src-id", default="(작업 트리)")
    ap.add_argument("--commit", default="(작업 트리)")
    ap.add_argument("--paths", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    # 결과 파일에는 자리를 적지 않는다 — 화면에만 찍어 어느 제품을 읽었는지 본다
    print("word2md 적재 자리: %s" % os.path.dirname(grid.__file__))
    paths = read_paths(args.paths)
    tally = collections.Counter()
    notes = collections.defaultdict(list)
    for key in ("table_docs", "zero_docs", "many_docs", "same_text_docs",
                "same_text_rows", "vcont_docs", "vcont_text_docs",
                "pic_units", "pic_docs", "hmerge_docs", "bold_docs"):
        notes[key] = set()
    for index, path in enumerate(paths, 1):
        full = path if os.path.isabs(path) else os.path.join(ROOT, path)
        measure(full, tally, notes)
        if index % 50 == 0:
            print("  … %d/%d" % (index, len(paths)), flush=True)
    text = report(args, tally, notes, len(paths))
    with io.open(args.out, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text + "\n")
    print("→ %s" % args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
