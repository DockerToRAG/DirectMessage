# -*- coding: utf-8 -*-
"""Q-72 ① · `TOC` 캐시 오라클의 **자리마다 표 칸 안인지** 센다.

## 왜 세는가

(가) 안은 "빈 번호 문단이 **표 칸 안**에 있으면 카운터를 올린다" 다. 그러므로
(가) 가 움직일 수 있는 자리는 **표 칸 안을 지나는 번호 사슬**뿐이다. 오라클
84자리가 전부 표 밖이면 (가) 는 그 오라클을 **깰 자리가 없다.**

## 어느 제품을 읽는가

`--product 이름=<03_src 경로>` 로 **인자로 받는다.** 작업 트리를 읽지 않는다 —
같은 가지에서 남이 `03_src` 를 고치고 있으면 작업 트리를 겨눈 측정이 그 사람의
미커밋 변경을 내 수로 적는다. 적재한 파일 경로를 **출력 머리에 찍는다.**

## 자리를 어떻게 가리키는가

캐시 항목의 앵커(`_Toc…`)는 본문 제목 문단의 `w:bookmarkStart/@w:name` 이다.
`walk.paragraphs` 가 그 문단의 **경로와 `in_table`** 을 함께 주므로 자리 판정은
제품의 라벨과 **무관하게** 된다 — 라벨이 없는 자리도 센다.

`in_table` 은 `dla/walk.Site` 의 값 그대로다. 경로 글자(`.rNcM`)를 정규식으로
다시 읽지 않는다 — 두 벌로 적으면 어긋난다.

## 판정

번호 글자의 **숫자 뭉치 열**을 견준다 (`q65_judge.verdict` 와 같은 코드를
import 해서 쓴다 — 두 벌로 적지 않는다).

## §6.6 — 이 도구는 **글자의 출력 횟수를 세지 않는다**

묻는 것은 **자리**(표 칸 안인가)와 **값의 옳음**이다. 0번(손실)·1번·2번
이상(중복)은 세지 않으므로 **이 수를 손실·중복의 근거로 쓸 수 없다.**
그 셋은 `q72_cmp.py` 가 같은 표에 찍는다.

사용법:

    python3 -I 05_external/tools/q72_cells.py \\
        --product base=/tmp/q72/base/03_src --product s3=/tmp/q72/s3/03_src \\
        --docx 05_external/data/au_gov/dtf_annual_2024-25.docx

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import q65_cache as Q                                      # noqa: E402
import q65_judge as J                                       # noqa: E402


def sites_by_anchor(src: str, docx: str):
    """`앵커 → (경로, in_table, container)` 와 적재한 파일.

    제품의 **라벨과 무관하게** 자리를 낸다 — 라벨이 없는 자리도 센다.
    """
    J._purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                           # noqa: PLC0415
        from word2md.dla import numbers, walk               # noqa: PLC0415
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        seats = {}
        for site in sites:
            for mark in site.para.bookmarks:
                name = getattr(mark, "name", "")
                if not name.startswith(Q.TOC_PREFIX):
                    continue
                seats.setdefault(name, (site.path, site.in_table,
                                        site.container))
        got = {}
        for one in numbers.label(doc, sites):
            got.setdefault(one.path, one.text)
        return seats, got, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        J._purge()


def run(docx: str, products):
    rows, _marks, _fields = Q.read(docx)
    seats = {}
    labels = {}
    where = {}
    for name, src in products:
        seats[name], labels[name], where[name] = sites_by_anchor(src, docx)

    by_anchor = {}
    for one in rows:
        by_anchor.setdefault(one["anchor"], []).append(one)
    cand = [val[0] for _key, val in sorted(by_anchor.items())
            if val[0]["number"] and val[0]["check"] == "가름 확인"]
    names = [one["anchor"] for one in cand]
    first = products[0][0]

    def text_of(name, anchor):
        seat = seats[name].get(anchor)
        if seat is None:
            return ""
        return labels[name].get(seat[0], "") or ""

    have_all = [one for one in names
                if all(text_of(n, one) for n, _s in products)]

    out = []
    out.append("# Q-72 ① · `TOC` 캐시 오라클의 자리 — **표 칸 안인가** · `%s`"
               % docx)
    out.append("")
    out.append("| 제품 | 적재한 파일 |")
    out.append("|---|---|")
    for name, _src in products:
        out.append("| `%s` | `%s` |" % (name, where[name]))
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 캐시 항목 (`_Toc` 하이퍼링크) | %d |" % len(rows))
    out.append("| 서로 다른 앵커 | %d |" % len(by_anchor))
    out.append("| **번호 있음 ∧ 가름 확인** = 판정 후보 | %d |" % len(cand))
    out.append("| 그 가운데 **모든 제품이 라벨을 냈다** = 판정 분모 | %d |"
               % len(have_all))
    out.append("")

    # ── 자리: 표 칸 안인가 ────────────────────────────────────────────
    def tally(keys):
        inside = [k for k in keys if (seats[first].get(k) or (None, None))[1]]
        return inside

    inside_all = tally(names)
    inside_den = tally(have_all)
    out.append("## 자리 — 표 칸 안인가 (`walk.Site.in_table`)")
    out.append("")
    out.append("| 묶음 | 분모 | **표 칸 안** | 표 밖 |")
    out.append("|---|---:|---:|---:|")
    out.append("| 판정 후보 | %d | **%d** | %d |"
               % (len(names), len(inside_all), len(names) - len(inside_all)))
    out.append("| 판정 분모 | %d | **%d** | %d |"
               % (len(have_all), len(inside_den),
                  len(have_all) - len(inside_den)))
    out.append("")
    if inside_all:
        out.append("표 칸 안인 자리:")
        out.append("")
        for anchor in inside_all:
            seat = seats[first][anchor]
            out.append("- `%s` 경로 `%s` container=`%s`"
                       % (anchor, seat[0], seat[2]))
        out.append("")

    # ── 자리마다 ─────────────────────────────────────────────────────
    head = ["#", "앵커", "경로", "**표 칸 안**", "**Word 캐시**"]
    for name, _src in products:
        head.append("제품 `%s`" % name)
    for name, _src in products:
        head.append("판정 `%s`" % name)
    out.append("## 자리마다")
    out.append("")
    out.append("| " + " | ".join(head) + " |")
    out.append("|" + "---|" * len(head))
    order = 0
    for anchor, val in sorted(by_anchor.items(),
                              key=lambda kv: kv[1][0]["order"]):
        one = val[0]
        order += 1
        seat = seats[first].get(anchor)
        line = ["%d" % order, "`%s`" % anchor,
                ("`%s`" % seat[0]) if seat else "**(본문에 없다)**",
                ("**예**" if seat and seat[1] else "아니오") if seat else "-",
                ("`%s`" % one["number"]) if one["number"] else "**(없다)**"]
        for name, _src in products:
            got = text_of(name, anchor)
            line.append(("`%s`" % got) if got else "**(라벨 없음)**")
        for name, _src in products:
            got = text_of(name, anchor)
            if not (one["number"] and one["check"] == "가름 확인"):
                line.append("-")
            elif not got:
                line.append("라벨 없음")
            else:
                kind, _m, _w = J.verdict(got, one["number"])
                line.append(kind)
        out.append("| " + " | ".join(line) + " |")
    out.append("")

    # ── 옮김: 되살아남과 죽음을 **같은 표에** ─────────────────────────
    if len(products) >= 2:
        out.append("## 옮김 — 되살아남과 죽음을 같은 표에 · 표 안/밖까지")
        out.append("")
        out.append("| 옮김 | 되살아난 자리 | 그 중 표 안 | 죽은 자리 | "
                   "그 중 표 안 | 맞음→맞음 | 틀림→틀림 |")
        out.append("|---|---:|---:|---:|---:|---:|---:|")
        detail = []
        for i in range(len(products) - 1):
            for j in range(i + 1, len(products)):
                a = products[i][0]
                b = products[j][0]
                up, down, same, both = [], [], 0, 0
                for anchor in have_all:
                    want = by_anchor[anchor][0]["number"]
                    ka, _m, _w = J.verdict(text_of(a, anchor), want)
                    kb, _m, _w = J.verdict(text_of(b, anchor), want)
                    if ka != "같다" and kb == "같다":
                        up.append(anchor)
                    elif ka == "같다" and kb != "같다":
                        down.append(anchor)
                    elif ka == "같다":
                        same += 1
                    else:
                        both += 1
                ins = [x for x in up if seats[first][x][1]]
                ind = [x for x in down if seats[first][x][1]]
                out.append("| `%s` → `%s` | %d | **%d** | %d | **%d** | %d | %d |"
                           % (a, b, len(up), len(ins), len(down), len(ind),
                              same, both))
                detail.append((a, b, up, down))
        out.append("")
        for a, b, up, down in detail:
            out.append("### `%s` → `%s`" % (a, b))
            out.append("")
            out.append("| 갈래 | 앵커 | 경로 | 표 칸 안 |")
            out.append("|---|---|---|---|")
            for anchor in up:
                seat = seats[first][anchor]
                out.append("| 되살아남 | `%s` | `%s` | %s |"
                           % (anchor, seat[0], "**예**" if seat[1] else "아니오"))
            for anchor in down:
                seat = seats[first][anchor]
                out.append("| 죽음 | `%s` | `%s` | %s |"
                           % (anchor, seat[0], "**예**" if seat[1] else "아니오"))
            if not up and not down:
                out.append("| (없다) | — | — | — |")
            out.append("")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", action="append", default=[],
                    help="이름=<03_src 경로>")
    ap.add_argument("--docx", required=True)
    args = ap.parse_args(argv)
    products = []
    for one in args.product:
        name, _, src = one.partition("=")
        if not src:
            ap.error("--product 는 이름=<경로> 꼴이다")
        products.append((name, os.path.abspath(src)))
    if not products:
        ap.error("--product 가 하나는 필요하다")
    sys.stdout.write(run(args.docx, products))
    return 0


if __name__ == "__main__":
    sys.exit(main())
