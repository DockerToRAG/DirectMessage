# -*- coding: utf-8 -*-
"""DC-1 — 표의 **분할 정복**. 측정 전용. 자르는 것은 분석용이고 출력용이 아니다.

    python3 05_external/tools/dc1_worker.py <문서>

## 나누기

    ① 가장자리를 뗀다            T2 의 정의 · **숨은 병합 반영** (T1b-1)
    ② 행 자르기                  본문 안의 **전폭 행**에서 자른다. 선언된
                                 것(`gridSpan`)과 숨은 병합으로 드러난 것을
                                 모두 포함한다. 이어진 전폭 행은 하나의 **띠**
    ③ 본문 구간                  띠와 띠 사이의 행들
    ④ 빈 행은 **자르는 근거가 아니다**. "빈 행에서도 잘랐다면 구간이 몇 개 더
       생기는가" 만 따로 센다
    ⑤ 열 자르기 (구간마다 **한 번만**)  구간의 왼쪽 끝이나 오른쪽 끝에서,
       **원점 하나가 그 구간의 모든 행을 덮는** 열 영역이 있으면 뗀다

괘선 대비와 행 서명이 바뀌는 지점에서는 **자르지 않는다** — 구간 안에서
머리를 판정하는 근거로만 쓴다.

## 다스리기 (구간마다)

    크기 · 행 서명의 연속 구간 · c′ · 되풀이 → 레코드 후보 / 서식 후보
    머리 행 등급과 머리 행 수      `70389ae` 의 `grade_row` 를 **구간에** 적용
    머리 열 등급                   같은 판정 함수의 `grade_col`
    괘선 대비                      머리 후보 행 **바로 아래**의 가로 격자선이
                                   본문 행 사이의 격자선과 다른가

`grade_row` 는 `roles` 에서 `body` 인 행만 본다. 구간에 적용하려면 그 구간의
행만 `body` 로 둔 `roles` 를 넘긴다 — **판정 함수를 고치지 않는다.**
"""
from __future__ import annotations

import collections
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.environ.get("W2M_ROOT") or os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "03_src"))
sys.path.insert(0, HERE)

from word2md import canon as _canon                         # noqa: E402
from word2md import parse                                   # noqa: E402
from word2md.dla import pipeline, walk                      # noqa: E402
import blayer                                               # noqa: E402
import header_worker as HW                                  # noqa: E402
import hidden_worker as H                                   # noqa: E402
import t1b1_worker as T                                     # noqa: E402


def bands(keep, full, blank):
    """이어진 전폭 행을 띠로 묶는다. **빈 행은 띠가 아니다.**"""
    hit = [r for r in keep if r in full and r not in blank]
    out, run = [], []
    for r in hit:
        if run and r == run[-1] + 1:
            run.append(r)
        else:
            if run:
                out.append(run)
            run = [r]
    if run:
        out.append(run)
    return out


def pieces(keep, cuts):
    """자르는 행을 뺀 뒤 남는 연속 구간."""
    out, run = [], []
    for r in keep:
        if r in cuts:
            if run:
                out.append(run)
            run = []
            continue
        run.append(r)
    if run:
        out.append(run)
    return out


def col_cut(mark, origin, width, seg):
    """구간의 왼·오른 끝에서 **원점 하나가 모든 행을 덮는** 열 영역."""
    def run(order):
        got = []
        for c in order:
            base = origin[seg[0]][c]
            if base is None or mark[seg[0]][c] == _canon.OUT:
                break
            if any(origin[r][c] != base for r in seg):
                break
            got.append(c)
        return got
    left = run(range(width))
    if left and len(left) < width:
        return ("왼쪽", left[0], left[-1])
    right = run(range(width - 1, -1, -1))
    if right and len(right) < width:
        return ("오른쪽", right[-1], right[0])
    return None


def sig_of(mark, origin, width, seg):
    """구간만으로 다시 잡은 논리 열 경계와 행 서명 (D-42 규칙 5)."""
    sub_mark = [mark[r] for r in seg]
    sub_origin = [origin[r] for r in seg]
    marks = _canon.bounds(sub_mark, sub_origin, width)
    sigs = [_canon.signature(sub_mark[n], sub_origin[n], marks)
            for n in range(len(seg))]
    return marks, sigs


def rule_line(layer, row, width):
    """가로 격자선 하나의 모양 — 열마다 `(값, val)`."""
    out = []
    for c in range(width):
        got = layer.H.get((row, c))
        if got is None:
            out.append("?")
        elif got[0] == blayer.LINE:
            out.append(got[3]["val"])
        else:
            out.append(got[0])
    return tuple(out)


def contrast(layer, width, seg, head_rows):
    """괘선 대비 — 머리 바로 아래 줄이 본문 줄들과 다른가."""
    if head_rows <= 0 or head_rows >= len(seg):
        return None
    under = rule_line(layer, seg[head_rows], width)
    others = [rule_line(layer, seg[n], width)
              for n in range(head_rows + 1, len(seg))]
    if not others:
        return None
    common = collections.Counter(others).most_common(1)[0][0]
    return {"under": list(under), "body": list(common),
            "differs": under != common}


def main():
    src = sys.argv[1]
    got = {"src": os.path.basename(src), "path": src}
    doc = parse.parse(src)
    labels = pipeline.run(doc)
    sheet = blayer.styles(src)
    style = HW.styles_map(src)
    sites = {s.path: s.table for s in walk.tables(doc)}
    got["tables"] = []
    for label in labels.tables:
        table = sites.get(label.path)
        if table is None:
            continue
        layer = blayer.Layer(table, sheet, mode="or")
        hide_v, hide_h, _lines = T.hidden(layer)
        mark, origin, hv, hh, _rev = H.merge(
            layer.mark, layer.origin, layer.width, layer.rows,
            hide_v, hide_h)
        shape = H.classify(table, mark, origin, layer.width)
        width = layer.width
        rows = list(range(layer.rows))
        full = set(shape["full"])
        blank = set(shape["blank"])
        body = set(shape["body"])
        edge = set(shape.get("edge", rows))
        keep = [r for r in rows if r not in edge]
        band = bands(keep, full, blank)
        cuts = {r for one in band for r in one}
        segs = pieces(keep, cuts)
        wide = pieces(keep, cuts | blank)        # 빈 행에서도 자른 경우
        band_off = bool(HW.look(table).get("noHBand"))
        roles = tuple(label.roles or ())
        table_grade = None
        if len(roles) == len(table.rows):
            rg, rn, rwhy = HW.grade_row(table, roles, style, band_off)
            cg, cwhy = HW.grade_col(table, roles, style, band_off, rn)
            table_grade = {"row": rg, "head_rows": rn, "why": rwhy,
                           "col": cg, "col_why": cwhy}
        out_segs = []
        for seg in segs:
            marks, sigs = sig_of(mark, origin, width, seg)
            inner = [n for n, r in enumerate(seg) if r in body]
            seq = [sigs[n] for n in inner]
            cprime = sum(1 for n in range(1, len(seq)) if seq[n] != seq[n - 1])
            seen, repeat = {}, False
            for value, _n in _canon._runs(seq):
                seen[value] = seen.get(value, 0) + 1
                if seen[value] >= 2:
                    repeat = True
            kind = ("레코드 후보" if (cprime <= 1 or repeat)
                    else "서식 후보")
            srole = ["full"] * len(table.rows)
            for r in seg:
                srole[r] = "body"
            grade = {"row": 4, "head_rows": 0, "why": "", "col": 4,
                     "col_why": ""}
            rg, rn, rwhy = HW.grade_row(table, tuple(srole), style, band_off)
            cg, cwhy = HW.grade_col(table, tuple(srole), style, band_off, rn)
            grade = {"row": rg, "head_rows": rn, "why": rwhy,
                     "col": cg, "col_why": cwhy}
            out_segs.append({
                "rows": seg, "n": len(seg),
                "logical": max(0, len(marks) - 1),
                "sigs": [list(x) for x in sigs],
                "runs": [[list(v), n] for v, n in _canon._runs(seq)],
                "cprime": cprime, "repeat": repeat, "kind": kind,
                "grade": grade,
                "col_cut": col_cut(mark, origin, width, seg),
                "contrast": contrast(layer, width, seg, rn),
            })
        got["tables"].append({
            "path": label.path, "d1": label.kind, "canon": label.canon,
            "rows": layer.rows, "width": width,
            "hv": hv, "hh": hh,
            "edge": sorted(edge), "bands": band,
            "blank": sorted(blank), "full": sorted(full),
            "segs": out_segs, "wide_segs": len(wide),
            "table_grade": table_grade,
            "grid": ["".join(line) for line in mark],
        })
    print(json.dumps(got, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except BaseException as exc:                        # noqa: BLE001
        print(json.dumps({"src": os.path.basename(sys.argv[1]),
                          "error": "%s: %s" % (type(exc).__name__, exc)},
                         ensure_ascii=False))
