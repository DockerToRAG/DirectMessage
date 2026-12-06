# -*- coding: utf-8 -*-
"""Q-72 · 표 `№` 열 — **(가) 분기가 어디서 발동하고 어디서 갈리는가**.

## 세 수를 가른다

| 수 | 묻는 것 |
|---|---|
| **발동** | 빈 번호 문단이 **표 칸 안**인 자리 — (가) 의 조건이 참인 자리 |
| **갈림** | 두 제품의 **라벨 글자가 다른** 자리 — 발동이 답을 바꾼 자리 |
| **보임** | 그 자리가 **출력에 번호 글자를 내는가** (정의 B) |

발동이 0 이 아니어도 갈림이 0 이면 **쓰이지 않는 분기**다 (`AGENTS.md` §4 가
장식 아이콘에서 그래서 안 넣었다). 셋을 한 표에 적는다.

## 발동을 어떻게 세는가

`walk.paragraphs` 의 `in_table` 과 **제품의 `numbers.effective`** 로 센다 —
"번호가 선언됐고 정의와 수준이 있는데 글자가 없다" 가 조건이다. 제품의 판정
함수를 쓰므로 **제품마다 따로** 센다. 벌 사이에 수가 다르면 그 사실이 보인다.

## `№` 열의 글자 있는 칸

같은 열은 경로 꼴로 모은다 — `^<tbl_path>\.r\d+c<col>\[`. 열은
`--lost`(Q-64 의 `Q64_lost289.jsonl`)가 적어 둔 `tbl_path`·`col` 에서 온다.
**열 머리 글자(`№`)로 고르지 않는다** — 낱말 목록을 판정에 쓰지 않는다.

## §6.6 — 글자를 **세 갈래로** 센다

이 도구는 라벨을 보는 자리이므로 **라벨 글자**의 세 갈래를 센다.

| 갈래 | 뜻 |
|---|---|
| **0번** | 앞 벌이 라벨을 냈는데 뒤 벌이 안 낸다 (**손실**) |
| 1번 | 양쪽이 같은 글자를 낸다 |
| **2번 이상** | 뒤 벌만 낸다 (**더해짐**) |

**출력 글자**의 세 갈래는 `q72_cmp.py` 가 센다 — 여기서 재는 것은 라벨이고
출력이 아니다. 그러므로 **이 수를 출력 손실·중복의 근거로 쓸 수 없다.**

사용법:

    python3 -I 05_external/tools/q72_numcol.py \\
        --product s3=/tmp/q72/s3/03_src --product s3ga=/tmp/q72/s3ga/03_src \\
        --paths 05_external/results/Q64_paths.txt \\
        --lost 05_external/results/Q64_lost289.jsonl

끝값은 언제나 0 이다 — **측정 도구이고 판정하지 않는다.**
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)


def _purge():
    for name in sorted(sys.modules):
        if name == "word2md" or name.startswith("word2md."):
            del sys.modules[name]


def scan(src: str, docx: str):
    """제품 하나로 한 문서를 훑는다.

    `(라벨 {경로: 글자}, 빈 번호 문단 {경로: 꼴}, 글자 {경로: 평문},
      표 안 {경로: in_table}, 적재한 파일)`.

    `꼴` 은 그 수준의 `w:numFmt` 다 — `bullet` 과 `none` 은 번호 글자를 내지
    않으므로 발동 수를 가를 때 쓴다. **분모에서 빼지 않고 갈라 적는다.**
    """
    _purge()
    sys.path.insert(0, src)
    try:
        from word2md import parse                           # noqa: PLC0415
        from word2md.dla import numbers, walk               # noqa: PLC0415
        where = numbers.__file__
        doc = parse.parse(docx)
        sites = walk.paragraphs(doc)
        labels = {}
        for one in numbers.label(doc, sites):
            labels[one.path] = one.text
        defs = {one.num_id: one for one in doc.numbering_defs}
        blank = {}
        text = {}
        inside = {}
        for site in sites:
            text[site.path] = site.para.text
            inside[site.path] = site.in_table
            if site.para.text.strip():
                continue
            got = numbers.effective(site.para)
            if got is None:
                continue
            num_id, ilvl, _source = got
            if num_id in ("", "0"):
                continue
            one = defs.get(num_id)
            if one is None:
                continue
            levels = {lvl.ilvl: lvl for lvl in one.levels}
            if ilvl not in levels:
                continue
            here = levels[ilvl]
            kind = here.fmt or ""
            if kind not in ("bullet", "none") and not here.text:
                kind = "none"
            blank[site.path] = kind
        return labels, blank, text, inside, where
    finally:
        if sys.path and sys.path[0] == src:
            sys.path.pop(0)
        _purge()


def read_lines(where: str):
    with io.open(where, encoding="utf-8") as fh:
        return [line.rstrip("\n") for line in fh if line.strip()]


def columns(lost: str):
    """`Q64_lost289.jsonl` 에서 `(문서, tbl_path, col)` 과 빈 칸 경로."""
    cols = {}
    cells = {}
    for line in read_lines(lost):
        one = json.loads(line)
        row = one.get("xml_row") or {}
        tbl = row.get("tbl_path")
        if not tbl:
            continue
        docx = one["docx"]
        col = int(row.get("col", 0))
        cols.setdefault((docx, tbl, col), 0)
        cols[(docx, tbl, col)] += 1
        cells.setdefault(docx, []).append(one["path"])
    return cols, cells


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--product", action="append", default=[],
                    help="이름=<03_src 경로>")
    ap.add_argument("--paths", required=True)
    ap.add_argument("--lost", default="")
    ap.add_argument("--root", default=".")
    args = ap.parse_args(argv)
    products = []
    for one in args.product:
        name, _, src = one.partition("=")
        products.append((name, os.path.abspath(src)))
    if len(products) < 2:
        ap.error("--product 를 둘 이상 준다 (갈림을 세려면 견줄 상대가 필요하다)")

    paths = read_lines(args.paths)
    cols, _cells = ({}, {})
    if args.lost:
        cols, _cells = columns(args.lost)
    col_docs = sorted({key[0] for key in cols})

    out = []
    out.append("# Q-72 · `№` 열 — 발동 · 갈림 · 보임")
    out.append("")
    out.append("| 제품 | 적재한 파일 |")
    out.append("|---|---|")

    got = {}
    where = {}
    broke = []
    for name, src in products:
        got[name] = {}
    for index, rel in enumerate(paths, start=1):
        docx = os.path.join(args.root, rel)
        for name, src in products:
            try:
                labels, blank, text, inside, loaded = scan(src, docx)
            except Exception as exc:                        # noqa: BLE001
                broke.append((index, rel, name, repr(exc)))
                continue
            where[name] = loaded
            got[name][index] = (labels, blank, text, inside)
    for name, _src in products:
        out.append("| `%s` | `%s` |" % (name, where.get(name, "(없다)")))
    out.append("")
    out.append("| 칸 | 수 |")
    out.append("|---|---:|")
    out.append("| 목록 전체 | %d |" % len(paths))
    out.append("| 변환이 터진 (문서, 제품) 짝 | %d |" % len(broke))
    out.append("")

    first = products[0][0]
    live = sorted(set.intersection(*[set(got[n]) for n, _s in products]))

    # ── 발동 ─────────────────────────────────────────────────────────
    out.append("## 발동 — 빈 번호 문단이 **표 칸 안**인 자리 (전수 %d경로)"
               % len(paths))
    out.append("")
    out.append("꼴을 갈라 적는다 — `bullet` 과 `none` 은 번호 글자를 내지 "
               "않는다. **분모에서 빼지 않는다.**")
    out.append("")
    out.append("| 제품 | 빈 번호 문단 | **표 칸 안** | 표 밖 | 문서 수(표 안) "
               "| 표 안 `bullet` | 표 안 `none` | **표 안 번호꼴** |")
    out.append("|---|---:|---:|---:|---:|---:|---:|---:|")
    for name, _src in products:
        total = hits = 0
        docs = set()
        kinds = {"bullet": 0, "none": 0, "번호": 0}
        for index in live:
            _lab, blank, _txt, inside = got[name][index]
            total += len(blank)
            hit = 0
            for key, kind in blank.items():
                if not inside.get(key):
                    continue
                hit += 1
                kinds[kind if kind in ("bullet", "none") else "번호"] += 1
            hits += hit
            if hit:
                docs.add(index)
        out.append("| `%s` | %d | **%d** | %d | %d | %d | %d | **%d** |"
                   % (name, total, hits, total - hits, len(docs),
                      kinds["bullet"], kinds["none"], kinds["번호"]))
    out.append("")
    out.append("### 발동 — **문서마다** (`%s` 로 센다)" % first)
    out.append("")
    out.append("| 색인 | 문서 | 표 안 발동 | `bullet` | `none` | **번호꼴** | "
               "표 밖 발동 |")
    out.append("|---|---|---:|---:|---:|---:|---:|")
    for index in live:
        _lab, blank, _txt, inside = got[first][index]
        hit = [key for key in blank if inside.get(key)]
        if not hit and not blank:
            continue
        if not hit:
            out.append("| %04d | `%s` | 0 | 0 | 0 | **0** | %d |"
                       % (index, paths[index - 1][-52:], len(blank)))
            continue
        kinds = {"bullet": 0, "none": 0, "번호": 0}
        for key in hit:
            kind = blank[key]
            kinds[kind if kind in ("bullet", "none") else "번호"] += 1
        out.append("| %04d | `%s` | %d | %d | %d | **%d** | %d |"
                   % (index, paths[index - 1][-52:], len(hit),
                      kinds["bullet"], kinds["none"], kinds["번호"],
                      len(blank) - len(hit)))
    out.append("")

    # ── 갈림 ─────────────────────────────────────────────────────────
    out.append("## 갈림 — 두 벌의 **라벨 글자가 다른 자리** · 세 갈래 (§6.6)")
    out.append("")
    out.append("| 옮김 | 바뀐 문서 | 다른 자리 | **0번(앞만 냈다)** | "
               "1번(같다) | **2번 이상(뒤만 냈다)** | 글자가 다르다 |")
    out.append("|---|---:|---:|---:|---:|---:|---:|")
    detail = {}
    for i in range(len(products) - 1):
        for j in range(i + 1, len(products)):
            a = products[i][0]
            b = products[j][0]
            docs = set()
            only_a = only_b = same = diff = 0
            rows = []
            for index in live:
                la = got[a][index][0]
                lb = got[b][index][0]
                for key in sorted(set(la) | set(lb)):
                    ta = la.get(key)
                    tb = lb.get(key)
                    if ta == tb:
                        same += 1
                        continue
                    docs.add(index)
                    if tb is None:
                        only_a += 1
                    elif ta is None:
                        only_b += 1
                    else:
                        diff += 1
                    rows.append((index, key, ta, tb))
            out.append("| `%s` → `%s` | %d | %d | **%d** | %d | **%d** | %d |"
                       % (a, b, len(docs), len(rows), only_a, same, only_b,
                          diff))
            detail[(a, b)] = rows
    out.append("")
    for (a, b), rows in detail.items():
        out.append("### `%s` → `%s` — 자리마다 (최대 60줄)" % (a, b))
        out.append("")
        out.append("| 색인 | 문서 | 경로 | **표 칸 안** | 빈 번호 문단인가 | "
                   "`%s` | `%s` |" % (a, b))
        out.append("|---|---|---|---|---|---|---|")
        if not rows:
            out.append("| — | **0자리** | — | — | — | — | — |")
        for index, key, ta, tb in rows[:60]:
            blank = got[a][index][1]
            inside = got[a][index][3]
            name = paths[index - 1]
            if len(name) > 48:
                name = name[:44] + "…"
            out.append("| %04d | `%s` | `%s` | %s | %s | %s | %s |"
                       % (index, name, key,
                          "**예**" if inside.get(key) else "아니오",
                          ("예 (`%s`)" % blank[key]) if key in blank
                          else "아니오 (글자가 있다)",
                          ("`%s`" % ta) if ta is not None else "**(없다)**",
                          ("`%s`" % tb) if tb is not None else "**(없다)**"))
        if len(rows) > 60:
            out.append("| … | (%d줄 더) | | | | |" % (len(rows) - 60))
        out.append("")

    # ── `№` 열 ───────────────────────────────────────────────────────
    if cols:
        out.append("## `№` 열 — 빈 칸과 **글자 있는 칸**")
        out.append("")
        out.append("분모는 `--lost` 가 적은 `tbl_path` 가 있는 줄이다 "
                   "(열 %d개 · 문서 %d개)." % (len(cols), len(col_docs)))
        out.append("")
        index_of = {rel: i for i, rel in enumerate(paths, start=1)}
        out.append("| 문서 | 표 | 열 | 빈 칸(목록) | 그 열의 칸 | "
                   "글자 있는 칸 | **라벨 받은 글자 있는 칸** |")
        out.append("|---|---|---:|---:|---:|---:|---:|")
        rich_rows = []
        tot = [0, 0, 0, 0]
        for (docx, tbl, col), count in sorted(cols.items()):
            rel = os.path.relpath(docx, "") if docx.startswith("/") else docx
            index = index_of.get(rel)
            if index is None or index not in live:
                out.append("| `%s` | `%s` | %d | %d | (목록 밖) | - | - |"
                           % (docx[-28:], tbl, col, count))
                continue
            pat = re.compile(r"^%s\.r\d+c%d\[" % (re.escape(tbl), col))
            text = got[first][index][2]
            seats = [key for key in text if pat.match(key)]
            rich = [key for key in seats if text[key].strip()]
            labeled = [key for key in rich if got[first][index][0].get(key)]
            tot[0] += count
            tot[1] += len(seats)
            tot[2] += len(rich)
            tot[3] += len(labeled)
            out.append("| `%s` | `%s` | %d | %d | %d | %d | **%d** |"
                       % (rel[-28:], tbl, col, count, len(seats), len(rich),
                          len(labeled)))
            for key in sorted(rich):
                rich_rows.append((index, rel, key, text[key]))
        out.append("| **합** | | | **%d** | **%d** | **%d** | **%d** |"
                   % tuple(tot))
        out.append("")
        out.append("### 글자 있는 칸 — 벌마다 라벨 글자")
        out.append("")
        head = ["색인", "문서", "경로", "칸 글자"]
        for name, _src in products:
            head.append("`%s`" % name)
        out.append("| " + " | ".join(head) + " |")
        out.append("|" + "---|" * len(head))
        shown = 0
        for index, rel, key, body in sorted(rich_rows):
            line = ["%04d" % index, "`%s`" % rel[-24:], "`%s`" % key,
                    "`%s`" % body.replace("|", "\\|")[:24]]
            for name, _src in products:
                one = got[name][index][0].get(key)
                line.append(("**`%s`**" % one) if one else "(라벨 없음)")
            out.append("| " + " | ".join(line) + " |")
            shown += 1
        out.append("")
        out.append("글자 있는 칸 %d곳 가운데 **라벨 글자가 있는 칸**을 "
                   "벌마다 센다:" % shown)
        out.append("")
        out.append("| 제품 | 번호가 보이는 칸 | 겹치는 값이 있는 칸 |")
        out.append("|---|---:|---:|")
        for name, _src in products:
            seen = [one for one in sorted(rich_rows)
                    if got[name][one[0]][0].get(one[2])]
            texts = [got[name][one[0]][0][one[2]] for one in seen]
            dup = sum(1 for one in texts if texts.count(one) > 1)
            out.append("| `%s` | **%d** | %d |" % (name, len(seen), dup))
        out.append("")

    if broke:
        out.append("## 변환이 터진 짝")
        out.append("")
        for index, rel, name, exc in broke:
            out.append("- %04d `%s` 제품 `%s` — %s" % (index, rel, name, exc))
        out.append("")
    sys.stdout.write("\n".join(out) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
