# -*- coding: utf-8 -*-
"""묶음 E 측정 — **"확실할 때만 푼다"** 정책의 규모 (사용자 결정 2026-12-04).

표로 남기는 것이 기본이다. 풀어도 **열 이름과 값의 결합을 잃지 않는다**
는 근거가 있을 때만 푼다. 판정은 **정규형 격자**와 **테두리 층**(D-60 의
충돌 규칙을 적용한 뒤)으로만 하고 고정 수치를 쓰지 않는다.

## 풀어도 되는 표 — 둘 중 하나

    (가) 1×1          묶을 열이 없으므로 풀어도 잃는 것이 없다
    (나) 정렬용 표     아래를 **모두** 만족한다
         · 정규형 격자에서 퇴화 (원래 1행이거나 가장자리를 뗀 뒤 본문 0행)
         · **보이는 선이 하나도 없다** — 테두리 층의 모든 구간이 "없음".
           표 스타일과 조건부 서식이 그리는 선을 포함한다
         · 칸 음영(`shd`)이 없다
         · 머리 행 선언(`tblHeader`)이 없고 표 스타일이 머리 서식을
           켜지 않았다

가장자리 전폭 행을 문단으로 꺼내는 것(A-4)은 그대로 둔다 — 전폭 행은
칸이 하나여서 결합을 잃지 않는다.

## 재는 것 셋

    ① 현행에서 풀리는 표 가운데 (가)·(나)를 만족하는 수와
      만족하지 않아 **표로 돌아가는** 수
    ② 원래 **2행 n열** 표 전부가 지금 어떻게 나가는지와 그 이유
    ③ 퇴화가 **아니면서** 선·음영·머리 선언이 모두 없는 여러 행 표
      (정렬용 후보) — 이번에는 풀지 않고 기록만 한다

    python3 -I 05_external/tools/e_unwrap.py <문서...>
"""

from __future__ import annotations

import argparse
import collections
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                          # noqa: E402
from word2md import ir0, parse                               # noqa: E402
from word2md.dla import pipeline as _pipeline                # noqa: E402
from word2md.dla import walk as _walk                        # noqa: E402

import blayer                                                # noqa: E402
import h1_decl as H1                                         # noqa: E402

# 현행이 푸는 라벨. **글자로 적는다** — `materialize._DEGEN` 을 읽으면
# 그 상수가 바뀔 때 측정도 같이 움직인다 (AGENTS §6.5)
UNWRAPPED = ("degenerate_row", "degenerate_col")


def visible_lines(layer) -> int:
    """테두리 층에서 **보이는 선**의 구간 수. 0 이면 선이 없다."""
    got = 0
    for store in (layer.H, layer.V):
        for value in store.values():
            if value[0] == blayer.LINE:
                got += 1
    return got


def has_shading(table: ir0.Table) -> int:
    """칸 음영(`w:shd`)이 있는 칸 수. 표·스타일 쪽은 따로 센다."""
    got = 0
    for row in table.rows:
        for cell in row.cells:
            prop = cell.props.get("tcPr/shd")
            if prop is None:
                continue
            # `w:fill="auto"` 와 `w:val="clear"` 는 칠하지 않는다
            if (prop.get("fill", "auto") in ("auto", "")
                    and prop.get("val", "clear") in ("clear", "nil", "")):
                continue
            got += 1
    return got


def header_rows(table: ir0.Table) -> int:
    """`w:tblHeader` 선언이 있는 행 수."""
    got = 0
    for row in table.rows:
        if row.props.get("trPr/tblHeader") is not None:
            got += 1
    return got


def style_header(sheet, table: ir0.Table) -> str:
    """표 스타일이 **머리 서식**을 켰는가. 켰으면 그 종류."""
    ident = getattr(table.style, "ident", "")
    got = sheet.get(ident)
    if not got:
        return ""
    flag = blayer.look(table)
    for kind in ("firstRow", "firstCol"):
        if kind in got.get("cond", {}) and flag.get(kind, True):
            return kind
    return ""


# `canon.analyze` 가 내는 퇴화 분류명. **글자로 적는다** (AGENTS §6.5).
# D-52 의 정의 — "원래 행이 1개 ∨ 가장자리를 뗀 뒤 본문 행이 0개" 이고
# 격자 검사 실패도 여기 든다
CANON_DEGENERATE = "퇴화"


def canon_degenerate(shape) -> str:
    """정규형 격자에서 퇴화인가. 퇴화면 그 사유.

    **처음에 `shape.logical <= 1` 과 영문 라벨을 봤고 틀렸다.**
    `canon.analyze` 의 `kind` 는 한글 분류명(`퇴화`·`레코드 후보`·
    `서식 후보`)이고 `logical` 은 본문 행 수가 아니라 **논리 열 수**다.
    그 오독으로 "퇴화가 아니다" 44개가 허수로 나왔다 — 그 44개는 전부
    `kind == "퇴화"` 이고 `logical == 2`(열이 둘)였다.
    """
    if shape.kind != CANON_DEGENERATE:
        return ""
    if len(shape.body) == 0:
        return "가장자리를 뗀 뒤 본문 0행"
    return "원래 1행 또는 격자 검사 실패"


def judge(table, layer, sheet, shape):
    """`(풀어도 되는가, 사유)`."""
    rows, cols = len(table.rows), layer.width
    if rows == 1 and cols == 1:
        return True, "(가) 1×1"
    degen = canon_degenerate(shape)
    if not degen:
        return False, "퇴화가 아니다"
    lines = visible_lines(layer)
    if lines:
        return False, "보이는 선 %d구간" % lines
    shade = has_shading(table)
    if shade:
        return False, "칸 음영 %d칸" % shade
    head = header_rows(table)
    if head:
        return False, "tblHeader %d행" % head
    said = style_header(sheet, table)
    if said:
        return False, "스타일 머리 서식 %s" % said
    return True, "(나) 정렬용 · %s" % degen


def measure(path):
    doc = parse.parse(path)
    labels = _pipeline.run(doc)
    sheet = blayer.styles(path)
    sites = {site.path: site.table for site in _walk.tables(doc)}
    out = collections.Counter()
    cases = collections.defaultdict(list)
    for one in labels.tables:
        table = sites.get(one.path)
        if table is None:
            continue
        layer = blayer.Layer(table, sheet)
        shape = _canon.analyze(table)
        ok, why = judge(table, layer, sheet, shape)
        now = one.kind in UNWRAPPED
        rows, cols = len(table.rows), layer.width

        if now:
            out["현행이 푼다"] += 1
            out["① 유지 (조건 만족)" if ok else "① 표로 돌아간다"] += 1
            if not ok and len(cases["표로 돌아간다"]) < 5:
                cases["표로 돌아간다"].append(
                    (one.path, one.kind, rows, cols, why, shape.kind,
                     _row_text(table)))
            elif ok and len(cases["유지"]) < 5:
                cases["유지"].append((one.path, one.kind, rows, cols, why,
                                      shape.kind, _row_text(table)))
        else:
            out["현행이 표로 둔다"] += 1
            if ok:
                out["① 새로 풀린다"] += 1
                if len(cases["새로 풀린다"]) < 5:
                    cases["새로 풀린다"].append(
                        (one.path, one.kind, rows, cols, why, shape.kind,
                         _row_text(table)))

        # ② 원래 2행
        if rows == 2:
            out["② 원래 2행"] += 1
            tag = ("가장자리 떼기" if shape.edge else
                   one.kind if one.kind in UNWRAPPED else
                   "한 행 잇기" if one.kind == "key_value" else
                   "표로 남는다")
            out["② " + tag] += 1
            if len(cases["2행 " + tag]) < 3:
                cases["2행 " + tag].append(
                    (one.path, one.kind, rows, cols, why, shape.kind,
                     _row_text(table)))

        # ③ 퇴화가 아니면서 선·음영·머리 선언이 모두 없는 여러 행 표
        if (not canon_degenerate(shape) and rows >= 2 and cols >= 2
                and not visible_lines(layer) and not has_shading(table)
                and not header_rows(table) and not style_header(sheet,
                                                                table)):
            out["③ 정렬용 후보"] += 1
            if len(cases["정렬용 후보"]) < 5:
                cases["정렬용 후보"].append(
                    (one.path, one.kind, rows, cols, "선·음영·머리 없음",
                     shape.kind, _row_text(table)))
    return out, cases


def _row_text(table) -> str:
    """첫 행의 칸 글자. 기호 격자를 사람이 보게."""
    if not table.rows:
        return ""
    out = []
    for cell in table.rows[0].cells:
        got = []
        for block in cell.blocks:
            if isinstance(block, ir0.Paragraph):
                got.append(block.text.strip())
        out.append(" ".join(got)[:18] or "·")
    return " | ".join(out)[:70]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("docs", nargs="+")
    args = ap.parse_args(argv)

    total = collections.Counter()
    docs = collections.Counter()
    shown = collections.defaultdict(list)
    bad = []
    for path in sorted(args.docs):
        try:
            got, cases = measure(path)
        except Exception as why:                            # noqa: BLE001
            bad.append((path, "%s: %s" % (type(why).__name__, why)))
            continue
        total.update(got)
        if got["① 표로 돌아간다"]:
            docs["표로 돌아간다"] += 1
        if got["③ 정렬용 후보"]:
            docs["정렬용 후보"] += 1
        if got["현행이 푼다"]:
            docs["현행이 푼다"] += 1
        for key, rows in cases.items():
            for row in rows:
                if len(shown[key]) < 5:
                    shown[key].append((os.path.basename(path),) + row)

    print("# 묶음 E · 표 풀기 정책 — \"확실할 때만 푼다\"")
    print()
    print("문서 %d개 · 파싱 실패 %d개" % (len(args.docs) - len(bad), len(bad)))
    print()
    print("## ① 현행에서 풀리는 표")
    print()
    print("%-26s %6d" % ("현행이 푼다", total["현행이 푼다"]))
    print("%-26s %6d" % ("  (가)·(나) 만족 — 유지", total["① 유지 (조건 만족)"]))
    print("%-26s %6d" % ("  **표로 돌아간다**", total["① 표로 돌아간다"]))
    print("%-26s %6d" % ("현행이 표로 둔다", total["현행이 표로 둔다"]))
    print("%-26s %6d" % ("  **새로 풀린다**", total["① 새로 풀린다"]))
    print()
    print("문서 — %s" % " · ".join("%s %d" % kv
                                  for kv in sorted(docs.items())))
    print()
    print("## ② 원래 2행 n열 표 — 지금 어떻게 나가는가")
    print()
    print("%-26s %6d" % ("원래 2행", total["② 원래 2행"]))
    for key in sorted(k for k in total if k.startswith("② ")
                      and k != "② 원래 2행"):
        print("%-26s %6d" % ("  " + key[2:], total[key]))
    print()
    print("## ③ 정렬용 후보 — 퇴화가 아니고 선·음영·머리가 없다")
    print()
    print("%-26s %6d" % ("정렬용 후보", total["③ 정렬용 후보"]))
    print("**이번에는 풀지 않고 기록만 한다** (나중에 LLM 판정 후보).")
    print()
    for key in sorted(shown):
        print("### %s — %d개" % (key, len(shown[key])))
        print()
        for name, path, kind, rows, cols, why, canon, text in shown[key]:
            print("   %-26s %-18s %dx%d  %-14s canon=%-14s %s"
                  % (name[:26], path, rows, cols, kind, canon, why))
            print("      첫 행  %s" % text)
        print()
    for path, why in bad:
        print("실패 %s — %s" % (path, why))
    return 0


if __name__ == "__main__":
    sys.exit(main())
